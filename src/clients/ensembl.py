import requests
import time

class EnsemblClient:
    BASE_URL = "https://rest.ensembl.org/sequence/id"

    def get_sequence_by_id(self, entity_id: str, start: int = None, end: int = None):
        """
        Fetches DNA sequence for a specific Ensembl ID (Gene, Transcript, or Translation).
        """
        params = {}
        if start: params["start"] = start
        if end: params["end"] = end
        params["content-type"] = "text/plain"

        url = f"{self.BASE_URL}/{entity_id}"
        
        try:
            response = requests.get(url, params=params)

            if response.status_code == 429:
                retry_after = float(response.headers.get("Retry-After", 1))
                time.sleep(retry_after)
                return self.get_sequence_by_id(entity_id, start, end)
                
            response.raise_for_status()
            return response.text
        except requests.exceptions.RequestException as e:
            print(f"Ensembl API Error: {e}")
            return None