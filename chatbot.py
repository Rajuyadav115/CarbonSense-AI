"""Lightweight NLP chatbot: TF-IDF + cosine similarity intent matching."""
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

INTENTS = [
    ("greeting", "hi hello hey good morning help start", "Hi! I'm CarbonBot. Ask me about reducing your carbon footprint, transport, food, electricity or waste."),
    ("what_is", "what is carbon footprint meaning define co2 emissions", "A carbon footprint is the total greenhouse gas emissions caused by your activities, expressed as kg of CO\u2082. Calculate yours on the left to see where you stand."),
    ("electricity", "reduce electricity bill power consumption energy saving ac fan led appliance", "Use LED bulbs, 5-star rated appliances and set your AC to 24-26\u00b0C. Each 1 kWh saved avoids about 0.82 kg of CO\u2082 in India."),
    ("solar", "solar rooftop panel renewable energy subsidy", "Rooftop solar can offset 30-50% of household power. In India, the PM Surya Ghar scheme offers subsidies for residential rooftop solar."),
    ("transport", "car travel commute fuel petrol diesel public transport metro bus carpool", "Cars emit about 0.17 kg CO\u2082/km versus 0.03 for metro/rail. Carpooling or taking metro for even half your trips cuts transport emissions sharply."),
    ("ev", "electric vehicle ev scooter bike charging", "EVs emit roughly half the CO\u2082 per km of petrol cars on India's current grid, and improve as the grid gets greener."),
    ("diet", "food diet vegetarian vegan meat chicken eating plant", "Food is a major source of emissions. Moving from a non-vegetarian to a vegetarian diet can save around 90 kg CO\u2082 per month."),
    ("waste", "waste recycle plastic compost garbage segregation", "Segregate dry and wet waste, compost kitchen scraps and recycle. Recycling can cut waste emissions by about 40%."),
    ("flights", "flight airplane air travel fly holiday trip", "Flying is carbon-intensive (about 0.15 kg CO\u2082 per km). For trips under 500 km, trains are a far greener choice."),
    ("trees", "trees plant offset forest afforestation", "One mature tree absorbs about 21 kg of CO\u2082 per year. Planting helps, but cutting emissions at the source matters most."),
    ("sdg", "sdg sustainable development goal climate action 13 united nations paris", "This project supports UN SDG 13 (Climate Action): taking urgent action to combat climate change and its impacts."),
    ("average", "average india world per person target emissions compare", "The average Indian emits about 158 kg CO\u2082/month (1.9 t/year); the world average is about 390 kg. A 1.5\u00b0C-compatible target is about 167 kg/month."),
]
_vec = TfidfVectorizer(ngram_range=(1, 2), stop_words="english")
_X = _vec.fit_transform([f"{n} {kw}" for n, kw, _ in INTENTS])


def reply(msg):
    sims = cosine_similarity(_vec.transform([msg]), _X)[0]
    i = int(sims.argmax())
    if sims[i] < 0.12:
        return "I'm not sure about that. Try asking about electricity, transport, diet, waste, flights, solar or how to compare with the India average."
    return INTENTS[i][2]
