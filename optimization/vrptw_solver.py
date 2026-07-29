import math
from typing import List, Dict, Any, Tuple
from ortools.constraint_solver import routing_enums_pb2
from ortools.constraint_solver import pywrapcp


def haversine_distance_km(lat1: float, lon1: float, lat2: float, lon2: float) -> float:
    """
    Computes great-circle distance in kilometers between two coordinates.
    """
    R = 6371.0
    dlat = math.radians(lat2 - lat1)
    dlon = math.radians(lon2 - lon1)
    a = (
        math.sin(dlat / 2.0) ** 2
        + math.cos(math.radians(lat1)) * math.cos(math.radians(lat2)) * math.sin(dlon / 2.0) ** 2
    )
    c = 2.0 * math.atan2(math.sqrt(a), math.sqrt(1.0 - a))
    return round(R * c, 2)


class VRPTWSolver:
    """
    Google OR-Tools Vehicle Routing Problem with Time Windows (VRPTW) Solver.
    """

    def __init__(
        self,
        depot_lat: float,
        depot_lon: float,
        vehicles: List[Dict[str, Any]],
        orders: List[Dict[str, Any]],
        avg_speed_kmh: float = 45.0,
        time_limit_sec: int = 5,
    ):
        self.depot_lat = depot_lat
        self.depot_lon = depot_lon
        self.vehicles = vehicles
        self.orders = orders
        self.avg_speed_kmh = max(10.0, avg_speed_kmh)
        self.time_limit_sec = time_limit_sec

        # Construct locations list: Index 0 is Depot, Index 1..N are Orders
        self.locations = [(depot_lat, depot_lon)]
        for o in orders:
            self.locations.append((o["lat"], o["lon"]))

        self.num_nodes = len(self.locations)
        self.num_vehicles = len(vehicles)

        # Distance & Time Matrices
        self.distance_matrix = self._build_distance_matrix()
        self.time_matrix = self._build_time_matrix()

    def _build_distance_matrix(self) -> List[List[int]]:
        """
        Builds distance matrix in meters.
        """
        matrix = []
        for i in range(self.num_nodes):
            row = []
            for j in range(self.num_nodes):
                if i == j:
                    row.append(0)
                else:
                    d_km = haversine_distance_km(
                        self.locations[i][0], self.locations[i][1],
                        self.locations[j][0], self.locations[j][1]
                    )
                    row.append(int(d_km * 1000.0))  # Distance in meters
            matrix.append(row)
        return matrix

    def _build_time_matrix(self) -> List[List[int]]:
        """
        Builds travel time matrix in minutes.
        """
        matrix = []
        for i in range(self.num_nodes):
            row = []
            for j in range(self.num_nodes):
                if i == j:
                    row.append(0)
                else:
                    d_meters = self.distance_matrix[i][j]
                    d_km = d_meters / 1000.0
                    travel_time_min = int(round((d_km / self.avg_speed_kmh) * 60.0))
                    # Add 10 mins service time at delivery node
                    service_time = 10 if j > 0 else 0
                    row.append(travel_time_min + service_time)
            matrix.append(row)
        return matrix

    def solve(self) -> Dict[str, Any]:
        """
        Solves the VRPTW model and returns route assignments and metrics.
        """
        if self.num_vehicles == 0 or self.num_nodes <= 1:
            return {
                "status": "INFEASIBLE",
                "routes": [],
                "unassigned_orders": [o.get("order_id") for o in self.orders],
                "total_distance_km": 0.0,
                "total_duration_min": 0.0,
            }

        # Create Index Manager and Routing Model
        manager = pywrapcp.RoutingIndexManager(self.num_nodes, self.num_vehicles, 0)
        routing = pywrapcp.RoutingModel(manager)

        # 1. Distance Transit Callback
        def distance_callback(from_index: int, to_index: int) -> int:
            from_node = manager.IndexToNode(from_index)
            to_node = manager.IndexToNode(to_index)
            return self.distance_matrix[from_node][to_node]

        transit_distance_idx = routing.RegisterTransitCallback(distance_callback)
        routing.SetArcCostEvaluatorOfAllVehicles(transit_distance_idx)

        # 2. Time Transit Callback & Time Dimension
        def time_callback(from_index: int, to_index: int) -> int:
            from_node = manager.IndexToNode(from_index)
            to_node = manager.IndexToNode(to_index)
            return self.time_matrix[from_node][to_node]

        transit_time_idx = routing.RegisterTransitCallback(time_callback)
        time_dim_name = "Time"
        routing.AddDimension(
            transit_time_idx,
            120,    # Allow up to 120 mins slack/waiting time
            1440,   # Max travel time per vehicle (24 hours in mins)
            False,  # Don't force start to zero
            time_dim_name
        )
        time_dimension = routing.GetDimensionOrDie(time_dim_name)

        # Add Time Windows per node
        # Depot time window
        time_dimension.CumulVar(manager.NodeToIndex(0)).SetRange(0, 1440)

        # Order time windows
        for i, order in enumerate(self.orders, start=1):
            node_idx = manager.NodeToIndex(i)
            tw_start = int(order.get("tw_start_min", 0))
            tw_end = int(order.get("tw_end_min", 1440))
            time_dimension.CumulVar(node_idx).SetRange(tw_start, tw_end)

        # 3. Capacity Callback & Capacity Dimension
        def demand_callback(from_index: int) -> int:
            from_node = manager.IndexToNode(from_index)
            if from_node == 0:
                return 0
            return int(self.orders[from_node - 1].get("weight_kg", 0))

        demand_callback_idx = routing.RegisterUnaryTransitCallback(demand_callback)
        capacities = [int(v.get("capacity_kg", 10000)) for v in self.vehicles]
        routing.AddDimensionWithVehicleCapacity(
            demand_callback_idx,
            0,            # null capacity slack
            capacities,   # vehicle capacities
            True,         # start cumul to zero
            "Capacity"
        )

        # 4. Allow Unassigned Nodes (Penalty)
        penalty = 1000000  # High penalty for dropping order
        for node in range(1, self.num_nodes):
            routing.AddDisjunction([manager.NodeToIndex(node)], penalty)

        # 5. Configure Solver Parameters
        search_parameters = pywrapcp.DefaultRoutingSearchParameters()
        search_parameters.first_solution_strategy = (
            routing_enums_pb2.FirstSolutionStrategy.PATH_CHEAPEST_ARC
        )
        search_parameters.local_search_metaheuristic = (
            routing_enums_pb2.LocalSearchMetaheuristic.GUIDED_LOCAL_SEARCH
        )
        search_parameters.time_limit.seconds = self.time_limit_sec

        # Solve Problem
        solution = routing.SolveWithParameters(search_parameters)

        if not solution:
            return {
                "status": "INFEASIBLE",
                "routes": [],
                "unassigned_orders": [o.get("order_id") for o in self.orders],
                "total_distance_km": 0.0,
                "total_duration_min": 0.0,
            }

        # Extract Solution Routes
        assigned_routes = []
        total_dist_meters = 0
        total_dur_mins = 0
        assigned_node_indices = set()

        for vehicle_id in range(self.num_vehicles):
            index = routing.Start(vehicle_id)
            v_info = self.vehicles[vehicle_id]
            route_stops = []
            route_dist_m = 0
            route_dur_m = 0

            while not routing.IsEnd(index):
                node_index = manager.IndexToNode(index)
                assigned_node_indices.add(node_index)

                time_var = time_dimension.CumulVar(index)
                arr_time = solution.Min(time_var)

                if node_index == 0:
                    route_stops.append({
                        "stop_type": "DEPOT_START",
                        "node_id": "DEPOT",
                        "lat": self.depot_lat,
                        "lon": self.depot_lon,
                        "arrival_time_min": arr_time,
                    })
                else:
                    order_info = self.orders[node_index - 1]
                    route_stops.append({
                        "stop_type": "DELIVERY",
                        "order_id": order_info.get("order_id"),
                        "order_code": order_info.get("order_code"),
                        "customer_name": order_info.get("customer_name"),
                        "lat": order_info["lat"],
                        "lon": order_info["lon"],
                        "weight_kg": order_info.get("weight_kg"),
                        "arrival_time_min": arr_time,
                    })

                previous_index = index
                index = solution.Value(routing.NextVar(index))
                route_dist_m += routing.GetArcCostForVehicle(previous_index, index, vehicle_id)

            # End Depot Stop
            end_node = manager.IndexToNode(index)
            time_var = time_dimension.CumulVar(index)
            arr_time = solution.Min(time_var)
            route_stops.append({
                "stop_type": "DEPOT_END",
                "node_id": "DEPOT",
                "lat": self.depot_lat,
                "lon": self.depot_lon,
                "arrival_time_min": arr_time,
            })

            route_dist_km = round(route_dist_m / 1000.0, 2)
            route_dur_mins = arr_time

            # Only include vehicle routes that serviced orders
            if len(route_stops) > 2:
                assigned_routes.append({
                    "vehicle_id": v_info.get("vehicle_id"),
                    "vehicle_plate": v_info.get("plate_no"),
                    "vehicle_type": v_info.get("type"),
                    "stops": route_stops,
                    "distance_km": route_dist_km,
                    "duration_min": route_dur_mins,
                })
                total_dist_meters += route_dist_m
                total_dur_mins += route_dur_mins

        # Find Unassigned Order IDs
        unassigned_orders = []
        for i, order in enumerate(self.orders, start=1):
            if i not in assigned_node_indices:
                unassigned_orders.append(order.get("order_id"))

        total_dist_km = round(total_dist_meters / 1000.0, 2)

        return {
            "status": "OPTIMAL" if len(unassigned_orders) == 0 else "FEASIBLE",
            "routes": assigned_routes,
            "unassigned_orders": unassigned_orders,
            "total_distance_km": total_dist_km,
            "total_duration_min": total_dur_mins,
        }
