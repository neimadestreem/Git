import requests
from bs4 import BeautifulSoup
import pandas as pd

def fetch_wiki_data():
    url = "https://fr.wikipedia.org/wiki/Ton_(Italie)"
    response = requests.get(url)
    
    if response.status_code != 200:
        print("Failed to fetch the page.")
        return

    soup = BeautifulSoup(response.content, 'html.parser')

    # Extract hameaux (hamlets)
    hamlets = []
    for item in soup.find_all('li'):  # Adjust the tag and class based on the actual structure
        if 'hameau' in item.text.lower():
            name = item.find('b').text if item.find('b') else "Unknown"
            description = item.text
            hamlets.append({"Nom": name, "Description": description})

    # Extract dates and events

    
    dates_events = []
    for paragraph in soup.find_all('p'):
        text = paragraph.text
        # Extract dates (basic regex for years)
        dates = re.findall(r'\b\d{4}\b', text)
        for date in dates:
            dates_events.append({"Date": date, "Événement": text.strip()})

    # Save to tables
    hamlets_df = pd.DataFrame(hamlets)
    dates_events_df = pd.DataFrame(dates_events)

    hamlets_df.to_csv('hamlets.csv', index=False, encoding='utf-8')
    dates_events_df.to_csv('dates_events.csv', index=False, encoding='utf-8')

    print("Data extraction complete. Files saved: hamlets.csv, dates_events.csv")

if __name__ == "__main__":
    fetch_wiki_data()