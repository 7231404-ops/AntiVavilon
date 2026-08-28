# -*- coding: utf-8 -*-

"""
A18 VISUAL PROFILES v1.0

Фирменные стили A18.SYSTEMS
"""

A18_PROFILES = {

    "industrial": """
A18.SYSTEMS industrial technology.
Heavy industry.
Engineering control center.
Kazakhstan enterprise environment.
Black titanium materials.
Premium B2B visualization.
""",

    "logistics": """
A18.SYSTEMS logistics intelligence.
Smart transportation.
Digital dispatch center.
Cargo routes visualization.
AI optimization.
Industrial cyber style.
""",

    "oil_gas": """
A18.SYSTEMS energy intelligence.
Oil and gas infrastructure.
Fuel terminal.
Safety monitoring.
AI analytics.
High-tech industrial design.
""",

    "security": """
A18.SYSTEMS security platform.
Cyber defense.
Monitoring center.
Tactical engineering interface.
Dark premium style.
""",

    "dashboard": """
A18.SYSTEMS AI dashboard.
Futuristic enterprise interface.
Data visualization.
Mission control center.
Premium software design.
"""
}


def get_profile(name):
    return A18_PROFILES.get(
        name,
        A18_PROFILES["industrial"]
    )
