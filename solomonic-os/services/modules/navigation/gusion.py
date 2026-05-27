# services/modules/navigation/gusion.py
"""
Gusion — Navigation & Search Domain

Name: Gusion
Domain: Navigation & Search
Class: navigation

Purpose: Select the correct path or option
"""

def select_path(**kwargs):
    """MVP: Select first option"""
    options = kwargs.get('options', [])
    selected = options[0] if options else None
    return {
        'status': 'success',
        'output': {
            'selected_option': selected,
            'rationale': 'mvp_default'
        },
        'error': None
    }