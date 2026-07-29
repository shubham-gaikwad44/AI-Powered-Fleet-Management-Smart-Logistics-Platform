from typing import List, Dict, Any


DEFAULT_FLEET_KNOWLEDGE_BASE: List[Dict[str, Any]] = [
    {
        "id": "DOC-SOP-01",
        "title": "Cold Chain Refrigerated Cargo Temperature & Humidity Control SOP",
        "category": "Cold Chain Logistics",
        "content": (
            "Cold chain shipments requiring temperature monitoring must maintain strict internal cargo compartment limits. "
            "For frozen pharmaceuticals and dairy products, temperature must remain between -18°C and -22°C at all times. "
            "If telemetry sensors report an internal temperature exceeding -15°C for over 15 continuous minutes, the driver must immediately "
            "pull over at the nearest certified service station, notify dispatch via the Fleet AI app, and activate auxiliary cooling compressor #2. "
            "Sensors record temperature logs every 30 seconds."
        ),
        "metadata": {"author": "Fleet Operations Compliance", "version": "v2.1", "year": "2026"}
    },
    {
        "id": "DOC-SOP-02",
        "title": "Vehicle Engine Overheating & Emergency Breakdown Response Protocol",
        "category": "Maintenance & Breakdown",
        "content": (
            "When telemetry alerts indicate engine temperature exceeds 105°C (221°F) or coolant pressure drops below 15 PSI: "
            "1. Driver must safely reduce speed, engage hazard lights, and pull over to the emergency hard shoulder. "
            "2. Turn off the engine immediately to prevent cylinder head warping or gasket failure. "
            "3. Do NOT open the radiator cap while the engine is hot to avoid steam burns. "
            "4. Log the incident in the Fleet AI Operations Dashboard under Maintenance Alert. "
            "5. Dispatch will automatically reroute nearby available heavy vehicles to transfer time-sensitive cargo within 45 minutes."
        ),
        "metadata": {"author": "Safety & Fleet Engineering", "version": "v3.0", "year": "2026"}
    },
    {
        "id": "DOC-SOP-03",
        "title": "Driver Duty Hours, Electronic Logging Device (ELD) & Rest Compliance",
        "category": "Regulatory Compliance",
        "content": (
            "In compliance with federal transportation regulations, commercial motor vehicle drivers are strictly limited to a maximum "
            "of 11 cumulative driving hours within a 14-hour duty window. Drivers must take a mandatory 30-minute rest break after 8 consecutive hours "
            "of driving. Upon reaching 11 driving hours, the driver must take a mandatory 10 consecutive hours off-duty. "
            "Automated ELD tracking will lock vehicle assignment dispatch if duty limits are exceeded."
        ),
        "metadata": {"author": "Legal & Regulatory Compliance", "version": "v1.4", "year": "2026"}
    },
    {
        "id": "DOC-SOP-04",
        "title": "Hazardous Goods & Chemical Cargo Transportation Regulations",
        "category": "Hazardous Materials",
        "content": (
            "Transporting Class 3 Flammable Liquids and Class 8 Corrosives requires mandatory UN Hazmat placarding on all 4 sides of the vehicle. "
            "Vehicles transporting hazardous goods are strictly prohibited from entering restricted tunnel zones (e.g. Lincoln Tunnel, Downtown Underpass) "
            "and must follow approved secondary truck bypass corridors. Drivers must carry a physical Emergency Response Guidebook (ERG) "
            "and verified bill of lading at all times."
        ),
        "metadata": {"author": "Hazmat Safety Bureau", "version": "v2.0", "year": "2026"}
    },
    {
        "id": "DOC-SOP-05",
        "title": "Eco-Driving Fuel Conservation & Speed Efficiency Standards",
        "category": "Sustainability & Fuel",
        "content": (
            "Fleet efficiency analysis proves that maintaining cruising speeds between 55 mph and 65 mph (88-105 km/h) optimizes fuel economy. "
            "Excessive engine idling exceeding 5 minutes burns up to 0.5 gallons (1.9 L) of fuel per hour without advancing distance. "
            "Drivers should utilize cruise control on flat highway routes and avoid rapid acceleration (>3.5 m/s²)."
        ),
        "metadata": {"author": "Sustainability & Energy Ops", "version": "v1.2", "year": "2026"}
    }
]


def get_default_knowledge_base_documents() -> List[Dict[str, Any]]:
    """
    Returns pre-built operational SOP knowledge base documents for fleet management RAG.
    """
    return DEFAULT_FLEET_KNOWLEDGE_BASE
