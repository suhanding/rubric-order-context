"""Build a full synthetic example for every condition."""
import json

from build import ORDERS, render

criteria = [
    {"id": "C1", "text": "Names an edible herb."},
    {"id": "C2", "text": "Recommends a container with drainage."},
    {"id": "C3", "text": "Specifies a watering schedule."},
    {"id": "C4", "text": "Mentions daily sunlight."},
    {"id": "C5", "text": "Explains when to harvest."},
    {"id": "C6", "text": "Suggests how to store spare leaves."},
]
context = {"input_text": "<TASK>Suggest a balcony herb garden.</TASK>\n"
                         "<RESPONSE>Grow basil in a pot with drainage. "
                         "Place it in daily sunlight and check the soil each morning. "
                         "Water when the surface feels dry.</RESPONSE>"}

if __name__ == "__main__":
    print(json.dumps({name: render("ruverbench", name, criteria, context, target=2)
                      for name in (*ORDERS, "J", "F_O", "F_S", "F_R", "T")}, indent=2))
