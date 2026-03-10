import requests
import csv
import json

base_url = "https://hapi.fhir.org/baseR4"
max_records = 50

def fetch_resource(resource_type):
    """"Pull records from FHIR API and return a list of resources"""
    print(f"Fetching {resource_type} records...")

    records = []
    url = f"{base_url}/{resource_type}?_count=50"

    while url and len(records) < max_records:
        response = requests.get(url,timeout=30)
        bundle = response.json()

        # Unpack the entries from the bundle 

        entries = bundle.get("entry",[])
        for entry in entries:
            records.append(entry["resource"])

        #Check if there's a next page
        url = None
        for link in bundle.get("link",[]):
            if link["relation"]== "next":
                url=link["url"]
    print(f" Got {len(records)} {resource_type} records")
    return records


def flatten_patient(resource):
    """Extract key fields from a raw patient resource into a flat dictionary."""

    #Safely grab nested lists 

    identifiers = resource.get("identifier", [])
    names = resource.get("name",[])

    # Pull the first identifier value if it exists

    idenifier_value = identifiers[0].get("value") if identifiers else None
    
    #Pull the names given and family
    given_name = None
    family_name = None
    if names: 
        given = names[0].get("given", [])
        given_name = given[0] if given else None
        family_name = names[0].get("family")

    return {
        "resource_type": "Patient",
        "id": resource.get("id"),
        "last_updated": resource.get("met", {}).get("lastUpdated"),
        "identifier": idenifier_value,
        "given_name": given_name,
        "family_name": family_name,
        "birth_date": resource.get("birthDate"),
        "gender": resource.get("gender")
    }

# Test it with just patient first

patients = fetch_resource("Patient")
flattended = flatten_patient(patients[0])
print(json.dumps(flattended, indent=2))

patients = fetch_resource("Patient")
encounters = fetch_resource("Encounter")
coverages = fetch_resource("Coverage")

print("\n--- PATIENT SAMPLE ---")
print(json.dumps(patients[0], indent=2))
print("\n--- ENCOUNTER SAMPLE ---")
print(json.dumps(encounters[0], indent=2))
print("\n--- COVERAGE SAMPLE ---")
print(json.dumps(coverages[0], indent=2))