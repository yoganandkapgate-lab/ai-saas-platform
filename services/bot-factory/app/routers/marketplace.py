from fastapi import APIRouter, HTTPException

router = APIRouter()

MARKETPLACE_TEMPLATES = [
    {
        "id": "restaurant_basic",
        "name": "Restaurant Bot",
        "industry": "restaurant",
        "description": "Table booking, menu display, order handling",
        "icon": "🍽️",
        "features": ["Table booking", "Menu display", "Order confirmation"],
    },
    {
        "id": "clinic_appointment",
        "name": "Clinic Bot",
        "industry": "clinic",
        "description": "Appointment scheduling, patient inquiries",
        "icon": "🏥",
        "features": ["Book appointments", "Doctor availability", "Patient records"],
    },
    {
        "id": "jewelry_showroom",
        "name": "Jewelry Showroom",
        "industry": "jewelry",
        "description": "Product catalog, inquiries, custom orders",
        "icon": "💎",
        "features": ["Product catalog", "Price inquiries", "Book appointment"],
    },
    {
        "id": "real_estate_basic",
        "name": "Real Estate Bot",
        "industry": "real_estate",
        "description": "Property listings, site visit booking",
        "icon": "🏠",
        "features": ["Property listings", "Site visit booking", "Price quotes"],
    },
    {
        "id": "salon_beauty",
        "name": "Salon Bot",
        "industry": "salon",
        "description": "Slot booking, service catalog",
        "icon": "💅",
        "features": ["Book slots", "Service list", "Packages"],
    },
    {
        "id": "coaching_center",
        "name": "Coaching Bot",
        "industry": "coaching",
        "description": "Course info, enrollment, fees",
        "icon": "📚",
        "features": ["Course details", "Admission form", "Fee structure"],
    },
    {
        "id": "retail_shop",
        "name": "Retail Shop Bot",
        "industry": "retail",
        "description": "Product catalog, order placement",
        "icon": "🛒",
        "features": ["Product catalog", "Check availability", "Place order"],
    },
    {
        "id": "hotel_booking",
        "name": "Hotel Bot",
        "industry": "hotel",
        "description": "Room booking, availability check",
        "icon": "🏨",
        "features": ["Room availability", "Book rooms", "Check rates"],
    },
    {
        "id": "ecommerce_store",
        "name": "Ecommerce Bot",
        "industry": "ecommerce",
        "description": "Product search, order tracking",
        "icon": "📦",
        "features": ["Product search", "Order status", "Support"],
    },
    {
        "id": "auto_custom",
        "name": "Custom Bot",
        "industry": "other",
        "description": "Start from scratch with your own config",
        "icon": "⚙️",
        "features": ["Custom greeting", "Your FAQs", "Your products"],
    },
]


@router.get("/templates")
async def get_templates():
    """List all marketplace templates."""
    return {"templates": MARKETPLACE_TEMPLATES}


@router.get("/templates/{template_id}")
async def get_template(template_id: str):
    """Get details of a specific template."""
    for t in MARKETPLACE_TEMPLATES:
        if t["id"] == template_id:
            return t
    raise HTTPException(status_code=404, detail="Template not found")