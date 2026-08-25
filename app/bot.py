import asyncio
import os
import django

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings")

django.setup()

from aiogram import Bot, Dispatcher, F
from aiogram.filters import Command
from aiogram.types import Message, CallbackQuery, InlineKeyboardMarkup, InlineKeyboardButton

from django.conf import settings
from app.models import User, Order


bot = Bot(token=settings.TELEGRAM_BOT_TOKEN)

dp = Dispatcher()



@dp.message(Command("start"))
async def start(message: Message):

    await message.answer(
        "👋 Привет!\n\n"
        "Это бот Uzum Market.\n\n"
        "Чтобы связать Telegram с аккаунтом магазина, "
        "напиши:\n\n"
        "/link username"
    )


@dp.message(Command("link"))
async def link_account(message: Message):

    parts = message.text.split()

    if len(parts) != 2:
        await message.answer(
            "Используй:\n"
            "/link username"
        )
        return

    username = parts[1]

    try:
        user = await asyncio.to_thread(
            User.objects.get,
            username=username
        )

    except User.DoesNotExist:

        await message.answer(
            "❌ Пользователь с таким username не найден."
        )

        return

    user.telegram_id = message.from_user.id

    await asyncio.to_thread(
        user.save
    )

    await message.answer(
        "✅ Telegram успешно привязан к аккаунту!\n\n"
        f"Username: {user.username}"
    )

@dp.callback_query(F.data.startswith("accept_order:"))
async def accept_order(callback: CallbackQuery):

    order_id = int(
        callback.data.split(":")[1]
    )

    try:

        order = await asyncio.to_thread(
            Order.objects.select_related("user").get,
            id=order_id
        )

    except Order.DoesNotExist:

        await callback.answer(
            "Заказ не найден.",
            show_alert=True
        )

        return


    order.status = "accepted"

    await asyncio.to_thread(
        order.save
    )


    await callback.message.edit_reply_markup(
        reply_markup=None
    )


    await callback.message.answer(
        f"✅ Заказ #{order.id} принят!"
    )

    telegram_id = order.user.telegram_id

    if telegram_id:

        await bot.send_message(
            telegram_id,
            f"✅ Ваш заказ #{order.id} принят!\n\n"
            f"Статус: Accepted"
        )


    await callback.answer(
        "Заказ принят!"
    )


@dp.callback_query(F.data.startswith("reject_order:"))
async def reject_order(callback: CallbackQuery):

    order_id = int(
        callback.data.split(":")[1]
    )

    try:

        order = await asyncio.to_thread(
            Order.objects.select_related("user").get,
            id=order_id
        )

    except Order.DoesNotExist:

        await callback.answer(
            "Заказ не найден.",
            show_alert=True
        )

        return


    order.status = "declined"

    await asyncio.to_thread(
        order.save
    )

    await callback.message.edit_reply_markup(
        reply_markup=None
    )


    await callback.message.answer(
        f"❌ Заказ #{order.id} отклонён."
    )


    telegram_id = order.user.telegram_id

    if telegram_id:

        await bot.send_message(
            telegram_id,
            f"❌ Ваш заказ #{order.id} был отклонён."
        )


    await callback.answer(
        "Заказ отклонён."
    )

async def main():

    print("🤖 Telegram bot started!")

    await dp.start_polling(bot)


if __name__ == "__main__":
    asyncio.run(main())