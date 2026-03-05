import pandas as pd

# Charger le fichier JSON
df = pd.read_json("22/results.json")

# Exporter en Excel
df.to_excel("22/results.xlsx", index=False)