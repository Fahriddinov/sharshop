import requests
import json

from django.conf import settings


def send_order_to_telegram(order):

    product = order.items.first().product
    item = order.items.first()
    user = order.user

    text = (
        f"🛍️ <b>Новый заказ!</b>\n\n"
        f"📦 <b>Товар:</b> {product.name}\n"
        f"💰 <b>Цена:</b> {order.total_price} сум\n"
        f"🔢 <b>Количество:</b> {item.quantity}\n\n"
        f"👤 <b>Пользователь:</b> {user.username}\n"
        f"📧 <b>Email:</b> {user.email}\n"
        f"📱 <b>Телефон:</b> {user.phone}\n\n"
        f"🆔 <b>Заказ:</b> #{order.id}"
    )

    keyboard = {
        "inline_keyboard": [
            [
                {
                    "text": "✅ Да, купить",
                    "callback_data": f"accept_order:{order.id}"
                },
                {
                    "text": "❌ Нет",
                    "callback_data": f"reject_order:{order.id}"
                }
            ]
        ]
    }

    url = (
        f"https://api.telegram.org/bot"
        f"{settings.TELEGRAM_BOT_TOKEN}/sendPhoto"
    )

    with open(product.image.path, "rb") as image:

        response = requests.post(
            url,
            data={
                "chat_id": settings.TELEGRAM_ADMIN_CHAT_ID,
                "caption": text,
                "parse_mode": "HTML",
                "reply_markup": json.dumps(keyboard)
            },
            files={
                "photo": image
            }
        )

    return response.json()