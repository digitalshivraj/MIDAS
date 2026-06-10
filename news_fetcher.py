import requests
import pandas as pd
from datetime import datetime, timezone

class AutomatedNews:
    """Scrapes Forex Factory's XML feed for high-impact USD events."""
    def __init__(self):
        self.url = "https://www.forexfactory.com/ff_calendar_thisweek.xml"

    def get_high_impact_events(self):
        try:
            response = requests.get(self.url, timeout=10)
            # Simple XML parsing for High Impact USD news
            df = pd.read_xml(response.content)
            # Filter for Gold-shaking events
            usd_high = df[(df['country'] == 'USD') & (df['impact'] == 'High')]
            
            event_times = []
            for _, row in usd_high.iterrows():
                # Combine date and time (Forex Factory XML is in UTC)
                dt_str = f"{row['date']} {row['time']}"
                event_times.append(datetime.strptime(dt_str, "%m-%d-%Y %H:%M%p").replace(tzinfo=timezone.utc))
            
            return event_times
        except Exception as e:
            print(f"⬡ News Sync Error: {e}")
            return []