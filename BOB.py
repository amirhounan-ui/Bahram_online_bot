import os
import logging
from telegram import Update
from telegram.ext import Application, CommandHandler, MessageHandler, filters, ConversationHandler, ContextTypes

# خواندن توکن از متغیر محیطی Render
TOKEN = os.environ.get('TOKEN')

if not TOKEN:
    raise ValueError("لطفاً توکن ربات را در متغیر محیطی TOKEN تنظیم کنید")

# فعال کردن لاگ
logging.basicConfig(
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    level=logging.INFO
)

# حالت‌های گفتگو
PRODUCT, SIZE = range(2)

# دیتابیس قیمت‌ها
PRICE_LIST = {
    "تیشرت": {"S": 50000, "M": 60000, "L": 70000, "XL": 80000},
    "کلاه": {"S": 20000, "M": 25000, "L": 30000, "XL": 35000},
    "لیوان": {"one-size": 15000}
}

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    user = update.message.from_user
    await update.message.reply_text(
        f"سلام {user.first_name}! به ربات استعلام قیمت خوش آمدید.\n"
        "لطفاً نام محصول مورد نظر خود را وارد کنید (مثلاً: تیشرت):"
    )
    return PRODUCT

async def get_product(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    user_product = update.message.text.strip()
    context.user_data['product'] = user_product

    if user_product in PRICE_LIST:
        available_sizes = list(PRICE_LIST[user_product].keys())
        size_list_text = ", ".join(available_sizes)
        
        await update.message.reply_text(
            f"محصول '{user_product}' انتخاب شد.\n"
            f"لطفاً سایز مورد نظر را وارد کنید. (سایزهای موجود: {size_list_text})"
        )
        return SIZE
    else:
        await update.message.reply_text(
            f"متأسفیم! محصول '{user_product}' در سیستم موجود نیست.\n"
            "لطفاً یک محصول دیگر وارد کنید:"
        )
        return PRODUCT

async def get_size_and_calculate(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    user_size = update.message.text.strip()
    user_product = context.user_data['product']

    try:
        product_prices = PRICE_LIST[user_product]
        final_price = product_prices[user_size]
        
        await update.message.reply_text(
            f"✅ قیمت نهایی:\n"
            f"📦 محصول: {user_product}\n"
            f"📏 سایز: {user_size}\n"
            f"💰 قیمت: {final_price:,} تومان"
        )
    except KeyError:
        available_sizes = list(PRICE_LIST[user_product].keys())
        size_list_text = ", ".join(available_sizes)
        await update.message.reply_text(
            f"❌ سایز '{user_size}' برای محصول '{user_product}' معتبر نیست.\n"
            f"لطفاً یکی از سایزهای موجود را وارد کنید: {size_list_text}"
        )
        return SIZE

    return ConversationHandler.END

async def cancel(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    await update.message.reply_text('استعلام قیمت لغو شد. اگر خواستید دوباره شروع کنید از /start استفاده کنید.')
    return ConversationHandler.END

def main() -> None:
    application = Application.builder().token(TOKEN).build()

    conv_handler = ConversationHandler(
        entry_points=[CommandHandler('start', start)],
        states={
            PRODUCT: [MessageHandler(filters.TEXT & ~filters.COMMAND, get_product)],
            SIZE: [MessageHandler(filters.TEXT & ~filters.COMMAND, get_size_and_calculate)],
        },
        fallbacks=[CommandHandler('cancel', cancel)],
    )

    application.add_handler(conv_handler)
    
    print("🤖 ربات در حال اجراست...")
    application.run_polling()

if __name__ == '__main__':
    main()