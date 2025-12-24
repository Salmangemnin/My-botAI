import logging
import asyncio
from telegram import Update
from telegram.ext import Application, CommandHandler, MessageHandler, filters, ContextTypes
import google.generativeai as genai

# --- الإعدادات الأساسية ---
# توكن تليجرام الخاص بك
TELEGRAM_TOKEN = "7665817919:AAHq5LhfuQWaLscrogk19g3n8BGTX6gbURU"
# مفتاح Gemini API الخاص بك
GEMINI_API_KEY = "AIzaSyBOYy0ZXrvg-EDOkHAOWwWBR2BBhz6crU4"

# إعداد ذكاء Gemini الاصطناعي
genai.configure(api_key=GEMINI_API_KEY)

# تعليمات النظام (System Instructions) لتحديد شخصية البوت
system_prompt = (
    "أنت مساعد ذكي مخصص لخدمة المجتمع العربي. "
    "أجب على الأسئلة بوضوح ودقة وباللغة العربية. "
    "يجب أن تذكر دائماً بأسلوب مهذب أنك من تصميم Sall99man إذا سُئلت عن مطورك."
)

model = genai.GenerativeModel(
    model_name="gemini-1.5-flash",
    system_instruction=system_prompt
)

# إعداد السجلات (Logging) لمراقبة الأداء في Koyeb
logging.basicConfig(
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s', 
    level=logging.INFO
)

# دالة الترحيب عند الضغط على /start
async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_name = update.effective_user.first_name
    welcome_message = (
        f"أهلاً بك يا {user_name} في بوت الخدمة المجتمعية 🌟\n\n"
        "أنا هنا للإجابة على تساؤلاتك ومساعدتك في مختلف المجالات.\n"
        "---------------------------------\n"
        "👨‍💻 تم التصميم والتطوير بواسطة: Sall99man\n"
        "---------------------------------\n"
        "تفضل، كيف يمكنني مساعدتك اليوم؟"
    )
    await update.message.reply_text(welcome_message)

# دالة معالجة الرسائل والرد عبر الذكاء الاصطناعي
async def handle_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_text = update.message.text
    
    # إشعار المستخدم بأن البوت يكتب (Typing...)
    await context.bot.send_chat_action(chat_id=update.effective_chat.id, action="typing")
    
    try:
        # إرسال النص إلى Gemini والحصول على الرد
        response = model.generate_content(user_text)
        
        if response.text:
            await update.message.reply_text(response.text)
        else:
            await update.message.reply_text("عذراً، لم أستطع فهم الطلب بشكل كامل، هل يمكنك إعادة صياغته؟")
            
    except Exception as e:
        logging.error(f"حدث خطأ: {e}")
        # رسائل خطأ ذكية للمستخدم
        if "429" in str(e):
            await update.message.reply_text("هناك ضغط كبير حالياً، يرجى الانتظار دقيقة والمحاولة مرة أخرى.")
        else:
            await update.message.reply_text("حدث خطأ تقني بسيط، جاري العمل على إصلاحه!")

# تشغيل البوت
def main():
    # استخدام drop_pending_updates لتجنب التوقف عند تراكم الرسائل
    application = Application.builder().token(TELEGRAM_TOKEN).build()

    # ربط الدوال بالأوامر والرسائل
    application.add_handler(CommandHandler("start", start))
    application.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_message))

    print("البوت يعمل الآن ومستعد لخدمة المجتمع...")
    application.run_polling(drop_pending_updates=True)

if __name__ == '__main__':
    main()
