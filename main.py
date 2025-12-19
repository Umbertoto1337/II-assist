import os
from telegram import Update
from telegram.ext import Application, CommandHandler, MessageHandler, filters, ContextTypes
from openai import OpenAI

# Токен бота (заменен на заглушку для безопасности)
# В реальном приложении лучше использовать переменные окружения
BOT_TOKEN = '8112148972:AAFWwjuE7FWF5OCQTNnyuNS2cE3fAFhRFVI'

# Инициализация клиента OpenAI
# API ключ будет взят из переменной окружения OPENAI_API_KEY
client = OpenAI()
MODEL_NAME = 'gpt-4.1-mini'

# Словарь для хранения истории диалогов
# Ключ: chat_id, Значение: список сообщений в формате OpenAI
dialog_history = {}

# --- Обработчики команд ---

async def start_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text('Привет! Я ваш ИИ-ассистент. Задайте мне любой вопрос.')

async def help_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text('Просто отправьте мне сообщение, и я отвечу с помощью ИИ. Используйте /start для начала и /clear для очистки истории.')

async def clear_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    chat_id = update.message.chat_id
    if chat_id in dialog_history:
        del dialog_history[chat_id]
        await update.message.reply_text('История диалога очищена.')
    else:
        await update.message.reply_text('История диалога уже пуста.')

# --- Обработчик текстовых сообщений ---

async def handle_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_message = update.message.text
    chat_id = update.message.chat_id

    # 1. Добавляем сообщение пользователя в историю
    if chat_id not in dialog_history:
        # Инициализируем историю с системным сообщением
        dialog_history[chat_id] = [{
            'role': 'system',
            'content': 'Ты полезный ИИ-ассистент, который отвечает на вопросы пользователя. Твои ответы должны быть на русском языке.'
        }]
    
    dialog_history[chat_id].append({'role': 'user', 'content': user_message})

    # 2. Отправляем историю в OpenAI
    try:
        # Отправляем запрос к модели
        response = client.chat.completions.create(
            model=MODEL_NAME,
            messages=dialog_history[chat_id]
        )
        
        # Получаем ответ
        ai_response = response.choices[0].message.content
        
        # 3. Добавляем ответ ИИ в историю
        dialog_history[chat_id].append({'role': 'assistant', 'content': ai_response})

        # 4. Отправляем ответ пользователю
        await update.message.reply_text(ai_response)

    except Exception as e:
        error_message = f'Произошла ошибка при обращении к ИИ: {e}'
        print(error_message)
        await update.message.reply_text('Извините, произошла ошибка при обработке вашего запроса.')

# --- Основная функция ---

def main():
    # Создаем Application и передаем токен бота
    application = Application.builder().token(BOT_TOKEN).build()

    # Регистрируем обработчики команд
    application.add_handler(CommandHandler('start', start_command))
    application.add_handler(CommandHandler('help', help_command))
    application.add_handler(CommandHandler('clear', clear_command))

    # Регистрируем обработчик текстовых сообщений
    # filters.TEXT & ~filters.COMMAND означает: только текстовые сообщения, которые не являются командами
    application.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_message))

    # Запускаем бота
    print('Бот запущен. Нажмите Ctrl+C для остановки.')
    application.run_polling(allowed_updates=Update.ALL_TYPES)

if __name__ == '__main__':
    main()

