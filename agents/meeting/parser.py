import re
from datetime import datetime
import logging

logger = logging.getLogger(__name__)

def parse_meeting_command(text: str):
    """
    Parses /meeting command text.
    Format: "Title" DD.MM HH:MM @user1 @user2
    Returns: dict or None
    """
    # Regex to capture title in quotes and the rest
    match = re.search(r'[\'"](.+?)[\'"]\s+(.+)', text)
    if not match:
        logger.warning(f"Failed to parse title from: {text}")
        return None

    title = match.group(1)
    rest = match.group(2)

    # Extract usernames
    participants = re.findall(r'@(\w+)', rest)
    
    # Extract date and time (DD.MM HH:MM)
    date_match = re.search(r'(\d{1,2}\.\d{1,2})\s+(\d{1,2}:\d{1,2})', rest)
    if not date_match:
        logger.warning(f"Failed to parse date/time from: {rest}")
        return None
        
    date_str = date_match.group(1)
    time_str = date_match.group(2)
    
    # Convert to ISO format (assuming current year if not specified, or handling year transition)
    try:
        current_year = datetime.now().year
        dt_str = f"{date_str}.{current_year} {time_str}"
        dt = datetime.strptime(dt_str, "%d.%m.%Y %H:%M")
        iso_datetime = dt.isoformat()
    except ValueError as e:
        logger.error(f"Date parsing error: {e}")
        return None

    return {
        "title": title,
        "datetime": iso_datetime,
        "participants": participants,
        "raw_date": f"{date_str} {time_str}"
    }

def parse_recorder_change(text: str):
    """
    Parses /rec command.
    Format: MEETING_ID @new_recorder
    """
    parts = text.strip().split()
    if len(parts) < 2:
        return None
    
    meeting_id = parts[0]
    # Find first username arg
    new_recorder = next((p.replace('@', '') for p in parts[1:] if p.startswith('@')), None)
    
    return {
        "meeting_id": meeting_id,
        "new_recorder": new_recorder
    }
