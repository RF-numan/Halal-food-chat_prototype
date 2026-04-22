import streamlit as st
from products import PRODUCTS


st.set_page_config(
    page_title="Halal Food Assistant Prototype",
    page_icon="🍽️",
    layout="wide",
)


def format_price(price: float) -> str:
    return f"£{price:.2f}"


def get_halal_items():
    return [item for item in PRODUCTS if item["halal_certified"]]


def get_vegan_items():
    return [item for item in PRODUCTS if item["vegan"]]


def get_meat_free_items():
    return [item for item in PRODUCTS if not item["contains_meat"]]


def get_filling_items():
    filling_words = ["wrap", "rice", "flatbread", "panini", "sandwich"]
    results = []

    for item in PRODUCTS:
        item_name = item["name"].lower()
        if item["category"] == "Lunch" or any(word in item_name for word in filling_words):
            results.append(item)

    return results


def detect_user_need(user_message: str) -> str:
    text = user_message.lower()

    if "halal" in text:
        return "halal"

    if "vegan" in text:
        return "vegan"

    if "vegetarian" in text:
        return "vegetarian"

    if "meat-free" in text or "meat free" in text:
        return "meat_free"

    if "vegetable" in text or "veg" in text:
        return "meat_free"

    if "filling" in text or "hungry" in text or "lunch" in text:
        return "filling"

    return "unknown"


def build_reply(user_message: str):
    need = detect_user_need(user_message)

    if need == "halal":
        halal_items = get_halal_items()

        if halal_items:
            return {
                "message": (
                    "Yes — we currently have these halal-certified options.\n\n"
                    "Would you like something light, filling, or spicy?"
                ),
                "products": halal_items,
                "note": None,
            }

        alternatives = get_meat_free_items()
        return {
            "message": (
                "Sorry, we do not currently have any halal-certified items available.\n\n"
                "I can still show you some vegetarian or vegan options that do not contain meat."
            ),
            "products": alternatives,
            "note": (
                "These are alternative non-meat options, but they are not labelled halal-certified."
            ),
        }

    if need == "vegan":
        vegan_items = get_vegan_items()
        return {
            "message": (
                "Here are our vegan options.\n\n"
                "Would you like something light, warm, or more filling?"
            ),
            "products": vegan_items,
            "note": None,
        }

    if need in ["vegetarian", "meat_free"]:
        meat_free_items = get_meat_free_items()
        return {
            "message": (
                "Here are our meat-free options.\n\n"
                "Would you like vegan-only options, or all meat-free choices?"
            ),
            "products": meat_free_items,
            "note": None,
        }

    if need == "filling":
        filling_items = get_filling_items()
        return {
            "message": (
                "These are good filling options.\n\n"
                "Do you want halal, vegan, or the full list?"
            ),
            "products": filling_items,
            "note": None,
        }

    return {
        "message": (
            "I can help with halal, vegan, vegetarian, or meat-free food options.\n\n"
            "Try asking something like:\n"
            "- Do you have halal food?\n"
            "- Show me vegan options\n"
            "- What meat-free food do you have?"
        ),
        "products": [],
        "note": None,
    }


def render_product_card(item: dict):
    with st.container(border=True):
        st.markdown(f"**{item['name']}**")
        st.write(f"{item['category']} · {format_price(item['price'])}")
        st.write(item["description"])

        tags = []
        if item["halal_certified"]:
            tags.append("Halal certified")
        if item["vegetarian"]:
            tags.append("Vegetarian")
        if item["vegan"]:
            tags.append("Vegan")
        if not item["contains_meat"]:
            tags.append("No meat")

        if tags:
            st.caption(" | ".join(tags))


# i keep the state here becuse streamlit rerun every time
if "messages" not in st.session_state:
    st.session_state.messages = [
        {
            "role": "assistant",
            "text": (
                "Hi — I’m your food assistant. I can help you find halal, vegan, "
                "vegetarian, or meat-free options. What would you like today?"
            ),
            "products": [],
            "note": None,
        }
    ]


st.title("Halal Food Recommendation Assistant")
st.write(
    "A simple AI-assisted product recommendation prototype for a fictional café or food retailer."
)

left_col, right_col = st.columns([1.5, 1])

with left_col:
    st.subheader("Chat")

    starter_cols = st.columns(4)
    starter_prompts = [
        "Do you have halal food?",
        "Show me vegan options",
        "I want something filling",
        "What meat-free food do you have?",
    ]

    for col, prompt in zip(starter_cols, starter_prompts):
        if col.button(prompt, use_container_width=True):
            user_message = {"role": "user", "text": prompt, "products": [], "note": None}
            assistant_reply = build_reply(prompt)

            st.session_state.messages.append(user_message)
            st.session_state.messages.append(
                {
                    "role": "assistant",
                    "text": assistant_reply["message"],
                    "products": assistant_reply["products"],
                    "note": assistant_reply["note"],
                }
            )

    for message in st.session_state.messages:
        with st.chat_message(message["role"]):
            st.write(message["text"])

            if message["products"]:
                for product in message["products"]:
                    render_product_card(product)

            if message["note"]:
                st.info(message["note"])

    user_input = st.chat_input("Ask for halal food, vegan options, or something filling...")

    if user_input:
        st.session_state.messages.append(
            {"role": "user", "text": user_input, "products": [], "note": None}
        )

        assistant_reply = build_reply(user_input)

        st.session_state.messages.append(
            {
                "role": "assistant",
                "text": assistant_reply["message"],
                "products": assistant_reply["products"],
                "note": assistant_reply["note"],
            }
        )
        st.rerun()

with right_col:
    st.subheader("What this prototype shows")

    with st.container(border=True):
        st.markdown(
            """
- Structured filtering using dietary attributes
- Safe handling of halal requests
- Fallback flow when halal items are unavailable
- Clear conversational guidance toward a purchase
            """
        )

    with st.container(border=True):
        st.markdown("**Prompt idea**")
        st.code(
            """You are a helpful food ordering assistant.
When a customer asks for halal food, first show only halal-certified products.
If no halal-certified products are available, apologise briefly and offer vegetarian or vegan alternatives.
Do not describe any item as halal unless it is explicitly marked halal-certified.
Be respectful, clear, and concise.
Help the customer continue toward a purchase decision.""",
            language="text",
        )

    with st.container(border=True):
        st.markdown("**Sample product data fields**")
        st.markdown(
            """
- name
- category
- price
- halal_certified
- vegetarian
- vegan
- contains_meat
- description
            """
        )