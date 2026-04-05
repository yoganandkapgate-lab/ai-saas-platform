"""
Industry Templates — defines per-industry defaults for bot generation.
Used by customizer.py to create industry-specific bots.
"""

INDUSTRY_TEMPLATES = {
    "jewelry": {
        "label": "Jewelry Shop",
        "products_label": "Products",
        "greeting_template": "Namaste! {business_name} mein aapka swagat hai. Kya main aapki koi madad kar sakta hoon?",
        "fallback_template": "Is baare mein aur jaankari ke liye humse directly contact karein.",
        "default_faqs": [
            {"q": "Gold/silver ke rate kya hain?", "a": "Aaj ke rates ke liye humse contact karein ya store visit karein."},
            {"q": "Kya custom jewelry banti hai?", "a": "Haan! Custom design ke liye appointment lein."},
            {"q": "Repair hoti hai?", "a": "Haan, hum sab tarah ki jewelry repair karte hain."},
        ],
        "sales_context": "Focus on product quality, purity (karat), current gold/silver rates, and design variety.",
        "support_context": "Handle repair queries, exchange policies, and delivery issues.",
        "lead_context": "Capture requirements for custom orders: design, metal, budget, occasion.",
    },
    "restaurant": {
        "label": "Restaurant / Dhaba / Cafe",
        "products_label": "Menu Items",
        "greeting_template": "Namaste! {business_name} mein aapka swagat hai. Table booking ya order ke liye main yahaan hoon!",
        "fallback_template": "Iske liye humse call karein ya seedha aa jayein.",
        "default_faqs": [
            {"q": "Timing kya hai?", "a": "Hum {timing} tak open hain."},
            {"q": "Home delivery hoti hai?", "a": "Haan, Swiggy/Zomato pe available hain."},
            {"q": "Table booking hoti hai?", "a": "Bilkul! WhatsApp pe naam aur time bata dein."},
        ],
        "sales_context": "Highlight popular dishes, daily specials, combo offers, and home delivery availability.",
        "support_context": "Handle order issues, wrong items, delivery delays, and complaints.",
        "lead_context": "Capture table bookings: date, time, number of people, occasion.",
    },
    "clinic": {
        "label": "Clinic / Hospital / Doctor",
        "products_label": "Services / Treatments",
        "greeting_template": "Namaste! {business_name} mein aapka swagat hai. Appointment ya koi bhi sawaal ke liye main yahaan hoon.",
        "fallback_template": "Kripya humse call karein ya reception pe sambark karein.",
        "default_faqs": [
            {"q": "Appointment kaise lein?", "a": "WhatsApp pe naam, date aur doctor ka naam bata dein."},
            {"q": "Fees kitni hai?", "a": "Consultation fees ke liye reception se confirm karein."},
            {"q": "Emergency mein kya karein?", "a": "Emergency ke liye turant {emergency_number} pe call karein."},
        ],
        "sales_context": "Explain available treatments, specialist doctors, facilities, and health packages.",
        "support_context": "Handle appointment rescheduling, report queries, and patient complaints empathetically.",
        "lead_context": "Capture appointment: patient name, age, symptoms, preferred doctor, date/time.",
    },
    "real_estate": {
        "label": "Real Estate / Property",
        "products_label": "Properties",
        "greeting_template": "Namaste! {business_name} mein aapka swagat hai. Property buy, sell ya rent ke liye main yahaan hoon!",
        "fallback_template": "Is property ke liye humare agent se baat karein — main unhe aapka number bhej deta hoon.",
        "default_faqs": [
            {"q": "Flats available hain?", "a": "Haan! Budget aur location batayein, main options dikhata hoon."},
            {"q": "Site visit ho sakti hai?", "a": "Bilkul! Date aur time batayein, visit arrange karenge."},
            {"q": "Home loan milti hai?", "a": "Haan, hum loan assistance bhi provide karte hain."},
        ],
        "sales_context": "Highlight property features, location advantages, pricing, possession date, and amenities.",
        "support_context": "Handle documentation queries, possession delays, and maintenance issues.",
        "lead_context": "Capture buyer requirements: BHK, budget, location, possession timeline, contact.",
    },
    "salon": {
        "label": "Salon / Spa / Beauty Parlour",
        "products_label": "Services",
        "greeting_template": "Namaste! {business_name} mein aapka swagat hai. Beauty services ke liye appointment book karein!",
        "fallback_template": "Is service ke liye seedha salon pe call karein.",
        "default_faqs": [
            {"q": "Haircut ki price kya hai?", "a": "Haircut ₹{price} se shuru hoti hai. Full price list ke liye poochhen."},
            {"q": "Appointment chahiye?", "a": "Haan, appointment recommended hai. Date aur time batayein."},
            {"q": "Home service hoti hai?", "a": "Haan! Home service available hai certain areas mein."},
        ],
        "sales_context": "Highlight services, packages, offers, and skilled staff expertise.",
        "support_context": "Handle complaints about services, scheduling conflicts, and refund requests.",
        "lead_context": "Capture booking: service type, preferred date/time, name, contact number.",
    },
    "coaching": {
        "label": "Coaching / Education / Tuition",
        "products_label": "Courses / Batches",
        "greeting_template": "Namaste! {business_name} mein aapka swagat hai. Admissions ya courses ke baare mein poochhein!",
        "fallback_template": "Iske liye humse directly baat karein — hum aapki help karenge.",
        "default_faqs": [
            {"q": "Kaunse subjects hain?", "a": "Hum {subjects} padhate hain. Details ke liye poochhen."},
            {"q": "Fees kitni hai?", "a": "Fees course aur batch ke hisab se alag hai. Demo class bhi available hai."},
            {"q": "Demo class hoti hai?", "a": "Haan! Free demo class ke liye naam aur class batayein."},
        ],
        "sales_context": "Highlight faculty expertise, results/success rate, batch timings, and fee structure.",
        "support_context": "Handle fee payment issues, study material queries, and attendance concerns.",
        "lead_context": "Capture admission interest: student name, class, subject, parent contact, timing preference.",
    },
    "retail": {
        "label": "Retail Shop / General Store",
        "products_label": "Products",
        "greeting_template": "Namaste! {business_name} mein aapka swagat hai. Kya dhundh rahe hain aap?",
        "fallback_template": "Is product ke baare mein store pe aayein ya call karein.",
        "default_faqs": [
            {"q": "Stock available hai?", "a": "Product name batayein, main check karta hoon."},
            {"q": "Delivery hoti hai?", "a": "Haan, local delivery available hai minimum order ke saath."},
            {"q": "Return policy kya hai?", "a": "7 din ke andar unused items return ho sakti hain bill ke saath."},
        ],
        "sales_context": "Highlight product availability, pricing, offers, and delivery options.",
        "support_context": "Handle returns, wrong items, delivery issues, and warranty claims.",
        "lead_context": "Capture bulk/custom orders: product, quantity, delivery address, contact.",
    },
    "hotel": {
        "label": "Hotel / Guest House / Resort",
        "products_label": "Rooms / Packages",
        "greeting_template": "Namaste! {business_name} mein aapka swagat hai. Room booking ke liye main yahaan hoon!",
        "fallback_template": "Booking ya enquiry ke liye reception pe call karein.",
        "default_faqs": [
            {"q": "Room available hai?", "a": "Check-in date aur guests ka number batayein, availability check karta hoon."},
            {"q": "Room ka rate kya hai?", "a": "Rates season ke hisab se hote hain. Date batayein for exact quote."},
            {"q": "Check-in time kya hai?", "a": "Check-in 12 PM aur check-out 11 AM hai."},
        ],
        "sales_context": "Highlight room types, amenities, location, packages, and special offers.",
        "support_context": "Handle booking modifications, complaints, and facility requests.",
        "lead_context": "Capture booking: check-in/out dates, room type, guests, contact, special requests.",
    },
    "ecommerce": {
        "label": "E-commerce / Online Store",
        "products_label": "Products",
        "greeting_template": "Hi! Welcome to {business_name}. How can I help you today?",
        "fallback_template": "For more help, please contact our support team.",
        "default_faqs": [
            {"q": "Order track karna hai?", "a": "Order ID batayein, main tracking details deta hoon."},
            {"q": "Return/refund kaise hoga?", "a": "Delivery ke 7 din andar return request raise kar sakte hain."},
            {"q": "Delivery kitne din mein?", "a": "3-7 business days. Express delivery bhi available hai."},
        ],
        "sales_context": "Highlight product features, pricing, discounts, delivery speed, and return policy.",
        "support_context": "Handle order tracking, returns, refunds, damaged items, and delivery issues.",
        "lead_context": "Capture bulk/wholesale inquiries: products, quantity, delivery location, contact.",
    },
    "other": {
        "label": "Other Business",
        "products_label": "Products / Services",
        "greeting_template": "Namaste! {business_name} mein aapka swagat hai. Kaise help kar sakta hoon?",
        "fallback_template": "Is baare mein humse directly contact karein.",
        "default_faqs": [
            {"q": "Aapki services kya hain?", "a": "Hum {description} provide karte hain."},
            {"q": "Contact kaise karein?", "a": "WhatsApp pe message karein ya call karein."},
            {"q": "Timing kya hai?", "a": "Hum Monday-Saturday 10AM-7PM available hain."},
        ],
        "sales_context": "Explain services clearly, pricing, and unique value proposition.",
        "support_context": "Handle queries and complaints professionally.",
        "lead_context": "Capture name, requirement, and contact number.",
    },
}


def get_industry(industry_key: str) -> dict:
    return INDUSTRY_TEMPLATES.get(industry_key, INDUSTRY_TEMPLATES["other"])


def get_all_industries() -> list[dict]:
    return [
        {"value": key, "label": val["label"]}
        for key, val in INDUSTRY_TEMPLATES.items()
    ]
