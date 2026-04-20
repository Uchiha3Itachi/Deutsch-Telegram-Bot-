import logging
import os
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import Application, CommandHandler, MessageHandler, filters, CallbackQueryHandler
import sqlite3
import json

# Enable logging
logging.basicConfig(
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s", level=logging.INFO
)
logger = logging.getLogger(__name__)

# Database Initialization
DATABASE_NAME = 'german_learning.db'

def init_db():
    conn = sqlite3.connect(DATABASE_NAME)
    cursor = conn.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY,
            telegram_id INTEGER UNIQUE NOT NULL,
            level TEXT DEFAULT 'Beginner',
            language TEXT DEFAULT 'English',
            current_lesson_id INTEGER DEFAULT 0,
            current_quiz_id INTEGER DEFAULT 0,
            progress TEXT DEFAULT '{}'
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS vocabulary (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            level TEXT NOT NULL,
            category TEXT NOT NULL,
            german_word TEXT NOT NULL,
            english_meaning TEXT NOT NULL,
            arabic_meaning TEXT,
            example_sentence TEXT,
            pronunciation_tip TEXT
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS lessons (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            level TEXT NOT NULL,
            category TEXT NOT NULL,
            title_english TEXT NOT NULL,
            title_arabic TEXT,
            content_english TEXT NOT NULL,
            content_arabic TEXT
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS quizzes (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            level TEXT NOT NULL,
            category TEXT NOT NULL,
            question_english TEXT NOT NULL,
            question_arabic TEXT,
            options_english TEXT NOT NULL,
            options_arabic TEXT,
            correct_answer_english TEXT NOT NULL,
            correct_answer_arabic TEXT
        )
    """)

    conn.commit()
    conn.close()

def get_user(telegram_id):
    conn = sqlite3.connect(DATABASE_NAME)
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM users WHERE telegram_id = ?", (telegram_id,))
    user = cursor.fetchone()
    conn.close()
    return user

def create_user(telegram_id):
    conn = sqlite3.connect(DATABASE_NAME)
    cursor = conn.cursor()
    cursor.execute("INSERT INTO users (telegram_id) VALUES (?) ON CONFLICT(telegram_id) DO NOTHING", (telegram_id,))
    conn.commit()
    conn.close()
    return get_user(telegram_id)

def update_user_level(telegram_id, level):
    conn = sqlite3.connect(DATABASE_NAME)
    cursor = conn.cursor()
    cursor.execute("UPDATE users SET level = ? WHERE telegram_id = ?", (level, telegram_id))
    conn.commit()
    conn.close()

def update_user_language(telegram_id, language):
    conn = sqlite3.connect(DATABASE_NAME)
    cursor = conn.cursor()
    cursor.execute("UPDATE users SET language = ? WHERE telegram_id = ?", (language, telegram_id))
    conn.commit()
    conn.close()

def get_vocabulary(level, language, category=None):
    conn = sqlite3.connect(DATABASE_NAME)
    cursor = conn.cursor()
    if category:
        cursor.execute("SELECT * FROM vocabulary WHERE level = ? AND category = ?", (level, category))
    else:
        cursor.execute("SELECT * FROM vocabulary WHERE level = ? ORDER BY RANDOM() LIMIT 1", (level,))
    vocab = cursor.fetchone()
    conn.close()
    return vocab

def get_lesson(level, language, category=None):
    conn = sqlite3.connect(DATABASE_NAME)
    cursor = conn.cursor()
    if category:
        cursor.execute("SELECT * FROM lessons WHERE level = ? AND category = ?", (level, category))
    else:
        cursor.execute("SELECT * FROM lessons WHERE level = ? ORDER BY RANDOM() LIMIT 1", (level,))
    lesson = cursor.fetchone()
    conn.close()
    return lesson

def get_quiz(level, language, category=None):
    conn = sqlite3.connect(DATABASE_NAME)
    cursor = conn.cursor()
    if category:
        cursor.execute("SELECT * FROM quizzes WHERE level = ? AND category = ?", (level, category))
    else:
        cursor.execute("SELECT * FROM quizzes WHERE level = ? ORDER BY RANDOM() LIMIT 1", (level,))
    quiz = cursor.fetchone()
    conn.close()
    return quiz

def update_user_progress(telegram_id, progress_key, value):
    conn = sqlite3.connect(DATABASE_NAME)
    cursor = conn.cursor()
    user = get_user(telegram_id)
    if user:
        progress = json.loads(user[6]) # progress is the 7th column now
        progress[progress_key] = value
        cursor.execute("UPDATE users SET progress = ? WHERE telegram_id = ?", (json.dumps(progress), telegram_id))
        conn.commit()
    conn.close()

# Localization dictionary
TEXTS = {
    'English': {
        'welcome': 'Hello! Welcome to the German Learning Bot. Please choose your preferred language:',
        'language_set': 'Your language has been set to English. What is your current German level?',
        'level_set': 'Your German level has been set to {}. Let\'s start learning!\n\nWhat would you like to do next?',
        'main_menu_prompt': 'What would you like to do next?',
        'learn_vocab': 'Learn Vocabulary',
        'take_lesson': 'Take a Lesson',
        'start_quiz': 'Start a Quiz',
        'my_progress': 'My Progress',
        'vocab_word': '**German Word:** {}\n**English Meaning:** {}\n**Example:** {}\n**Pronunciation:** {}\n\nCategory: {}',
        'vocab_word_no_example': '**German Word:** {}\n**English Meaning:** {}\n**Pronunciation:** {}\n\nCategory: {}',
        'vocab_word_no_pronunciation': '**German Word:** {}\n**English Meaning:** {}\n**Example:** {}\n\nCategory: {}',
        'vocab_word_basic': '**German Word:** {}\n**English Meaning:** {}\n\nCategory: {}',
        'no_vocab': 'No vocabulary found for your level.',
        'next_word': 'Next Word',
        'back_to_main': 'Back to Main Menu',
        'lesson_content': '**Lesson: {}**\n\n{}\n\nCategory: {}',
        'no_lessons': 'No lessons found for your level.',
        'next_lesson': 'Next Lesson',
        'quiz_question': '**Quiz Question:**\n{}',
        'no_quizzes': 'No quizzes found for your level.',
        'correct': 'Correct! Well done!\n\n',
        'incorrect': 'Incorrect. The correct answer was: {}\n\n',
        'progress_title': '**Your Progress:**\n\n',
        'current_level': 'Current Level: {}',
        'words_learned': 'Words Learned: {}',
        'quizzes_completed': 'Quizzes Completed: {}',
        'correct_answers': 'Correct Answers: {}',
        'start_first': 'Please start with /start first.',
        'help_text': 'Use /start to begin or restart the learning process.',
    },
    'Arabic': {
        'welcome': 'مرحباً! أهلاً بك في بوت تعلم الألمانية. الرجاء اختيار لغتك المفضلة:',
        'language_set': 'تم تعيين لغتك إلى العربية. ما هو مستواك الحالي في اللغة الألمانية؟',
        'level_set': 'تم تعيين مستواك في اللغة الألمانية إلى {}. لنبدأ التعلم!\n\nماذا تود أن تفعل بعد ذلك؟',
        'main_menu_prompt': 'ماذا تود أن تفعل بعد ذلك؟',
        'learn_vocab': 'تعلم المفردات',
        'take_lesson': 'خذ درساً',
        'start_quiz': 'ابدأ اختباراً',
        'my_progress': 'تقدمي',
        'vocab_word': '**الكلمة الألمانية:** {}\n**المعنى العربي:** {}\n**مثال:** {}\n**النطق:** {}\n\nالفئة: {}',
        'vocab_word_no_example': '**الكلمة الألمانية:** {}\n**المعنى العربي:** {}\n**النطق:** {}\n\nالفئة: {}',
        'vocab_word_no_pronunciation': '**الكلمة الألمانية:** {}\n**المعنى العربي:** {}\n**مثال:** {}\n\nالفئة: {}',
        'vocab_word_basic': '**الكلمة الألمانية:** {}\n**المعنى العربي:** {}\n\nالفئة: {}',
        'no_vocab': 'لم يتم العثور على مفردات لمستواك.',
        'next_word': 'الكلمة التالية',
        'back_to_main': 'العودة إلى القائمة الرئيسية',
        'lesson_content': '**الدرس: {}**\n\n{}\n\nالفئة: {}',
        'no_lessons': 'لم يتم العثور على دروس لمستواك.',
        'next_lesson': 'الدرس التالي',
        'quiz_question': '**سؤال الاختبار:**\n{}',
        'no_quizzes': 'لم يتم العثور على اختبارات لمستواك.',
        'correct': 'صحيح! أحسنت!\n\n',
        'incorrect': 'غير صحيح. الإجابة الصحيحة كانت: {}\n\n',
        'progress_title': '**تقدمك:**\n\n',
        'current_level': 'المستوى الحالي: {}',
        'words_learned': 'الكلمات التي تعلمتها: {}',
        'quizzes_completed': 'الاختبارات المكتملة: {}',
        'correct_answers': 'الإجابات الصحيحة: {}',
        'start_first': 'الرجاء البدء بـ /start أولاً.',
        'help_text': 'استخدم /start للبدء أو إعادة تشغيل عملية التعلم.',
    }
}

def get_text(telegram_id, key):
    user = get_user(telegram_id)
    lang = user[3] if user else 'English' # language is the 4th column
    return TEXTS.get(lang, TEXTS['English']).get(key, TEXTS['English'][key])

# Command Handlers
async def start(update: Update, context) -> None:
    user_telegram_id = update.effective_user.id
    create_user(user_telegram_id)
    
    keyboard = [
        [InlineKeyboardButton("English", callback_data="set_lang_English")],
        [InlineKeyboardButton("العربية", callback_data="set_lang_Arabic")]
    ]
    reply_markup = InlineKeyboardMarkup(keyboard)
    await update.message.reply_text(
        TEXTS['English']['welcome'], # Default to English for initial language selection
        reply_markup=reply_markup
    )

async def help_command(update: Update, context) -> None:
    user_telegram_id = update.effective_user.id
    await update.message.reply_text(get_text(user_telegram_id, 'help_text'))

async def set_language(update: Update, context) -> None:
    query = update.callback_query
    await query.answer()
    language = query.data.split("_")[2]
    user_telegram_id = query.effective_user.id
    update_user_language(user_telegram_id, language)
    
    # Now ask for level in the chosen language
    keyboard = [
        [InlineKeyboardButton("Beginner", callback_data="set_level_Beginner")],
        [InlineKeyboardButton("A1", callback_data="set_level_A1"),
         InlineKeyboardButton("A2", callback_data="set_level_A2")],
        [InlineKeyboardButton("B1", callback_data="set_level_B1"),
         InlineKeyboardButton("B2", callback_data="set_level_B2")],
        [InlineKeyboardButton("C1", callback_data="set_level_C1")]
    ]
    reply_markup = InlineKeyboardMarkup(keyboard)
    await query.edit_message_text(
        get_text(user_telegram_id, 'language_set'),
        reply_markup=reply_markup
    )

async def set_level(update: Update, context) -> None:
    query = update.callback_query
    await query.answer()
    level = query.data.split("_")[2]
    user_telegram_id = query.effective_user.id
    update_user_level(user_telegram_id, level)
    await query.edit_message_text(
        get_text(user_telegram_id, 'level_set').format(level),
        reply_markup=main_menu_keyboard(user_telegram_id)
    )

def main_menu_keyboard(telegram_id):
    keyboard = [
        [InlineKeyboardButton(get_text(telegram_id, 'learn_vocab'), callback_data="show_vocabulary")],
        [InlineKeyboardButton(get_text(telegram_id, 'take_lesson'), callback_data="show_lesson")],
        [InlineKeyboardButton(get_text(telegram_id, 'start_quiz'), callback_data="start_quiz")],
        [InlineKeyboardButton(get_text(telegram_id, 'my_progress'), callback_data="show_progress")]
    ]
    return InlineKeyboardMarkup(keyboard)

async def show_vocabulary(update: Update, context) -> None:
    query = update.callback_query
    await query.answer()
    user_telegram_id = query.effective_user.id
    user = get_user(user_telegram_id)
    if not user:
        await query.edit_message_text(get_text(user_telegram_id, 'start_first'))
        return
    level = user[2]
    language = user[3]
    vocab = get_vocabulary(level, language)
    if vocab:
        german_word = vocab[3]
        english_meaning = vocab[4]
        arabic_meaning = vocab[5]
        example_sentence = vocab[6]
        pronunciation_tip = vocab[7]
        category = vocab[2]

        if language == 'English':
            if example_sentence and pronunciation_tip:
                message_text = get_text(user_telegram_id, 'vocab_word').format(german_word, english_meaning, example_sentence, pronunciation_tip, category)
            elif example_sentence:
                message_text = get_text(user_telegram_id, 'vocab_word_no_pronunciation').format(german_word, english_meaning, example_sentence, category)
            elif pronunciation_tip:
                message_text = get_text(user_telegram_id, 'vocab_word_no_example').format(german_word, english_meaning, pronunciation_tip, category)
            else:
                message_text = get_text(user_telegram_id, 'vocab_word_basic').format(german_word, english_meaning, category)
        else: # Arabic
            if example_sentence and pronunciation_tip:
                message_text = get_text(user_telegram_id, 'vocab_word').format(german_word, arabic_meaning, example_sentence, pronunciation_tip, category)
            elif example_sentence:
                message_text = get_text(user_telegram_id, 'vocab_word_no_pronunciation').format(german_word, arabic_meaning, example_sentence, category)
            elif pronunciation_tip:
                message_text = get_text(user_telegram_id, 'vocab_word_no_example').format(german_word, arabic_meaning, pronunciation_tip, category)
            else:
                message_text = get_text(user_telegram_id, 'vocab_word_basic').format(german_word, arabic_meaning, category)

        await query.edit_message_text(message_text, parse_mode="Markdown", reply_markup=vocabulary_keyboard(user_telegram_id))
    else:
        await query.edit_message_text(get_text(user_telegram_id, 'no_vocab'), reply_markup=main_menu_keyboard(user_telegram_id))

def vocabulary_keyboard(telegram_id):
    keyboard = [
        [InlineKeyboardButton(get_text(telegram_id, 'next_word'), callback_data="show_vocabulary")],
        [InlineKeyboardButton(get_text(telegram_id, 'back_to_main'), callback_data="main_menu")]
    ]
    return InlineKeyboardMarkup(keyboard)

async def show_lesson(update: Update, context) -> None:
    query = update.callback_query
    await query.answer()
    user_telegram_id = query.effective_user.id
    user = get_user(user_telegram_id)
    if not user:
        await query.edit_message_text(get_text(user_telegram_id, 'start_first'))
        return
    level = user[2]
    language = user[3]
    lesson = get_lesson(level, language)
    if lesson:
        title = lesson[3] if language == 'English' else lesson[4]
        content = lesson[5] if language == 'English' else lesson[6]
        category = lesson[2]
        message_text = get_text(user_telegram_id, 'lesson_content').format(title, content, category)
        await query.edit_message_text(message_text, parse_mode="Markdown", reply_markup=lesson_keyboard(user_telegram_id))
    else:
        await query.edit_message_text(get_text(user_telegram_id, 'no_lessons'), reply_markup=main_menu_keyboard(user_telegram_id))

def lesson_keyboard(telegram_id):
    keyboard = [
        [InlineKeyboardButton(get_text(telegram_id, 'next_lesson'), callback_data="show_lesson")],
        [InlineKeyboardButton(get_text(telegram_id, 'back_to_main'), callback_data="main_menu")]
    ]
    return InlineKeyboardMarkup(keyboard)

async def start_quiz(update: Update, context) -> None:
    query = update.callback_query
    await query.answer()
    user_telegram_id = query.effective_user.id
    user = get_user(user_telegram_id)
    if not user:
        await query.edit_message_text(get_text(user_telegram_id, 'start_first'))
        return
    level = user[2]
    language = user[3]
    quiz = get_quiz(level, language)
    if quiz:
        context.user_data["current_quiz"] = quiz
        question = quiz[3] if language == 'English' else quiz[4]
        options = json.loads(quiz[5]) if language == 'English' else json.loads(quiz[6])
        
        keyboard = []
        for option in options:
            keyboard.append([InlineKeyboardButton(option, callback_data=f"quiz_answer_{option}")])
        keyboard.append([InlineKeyboardButton(get_text(user_telegram_id, 'back_to_main'), callback_data="main_menu")])
        reply_markup = InlineKeyboardMarkup(keyboard)
        await query.edit_message_text(get_text(user_telegram_id, 'quiz_question').format(question), parse_mode="Markdown", reply_markup=reply_markup)
    else:
        await query.edit_message_text(get_text(user_telegram_id, 'no_quizzes'), reply_markup=main_menu_keyboard(user_telegram_id))

async def check_quiz_answer(update: Update, context) -> None:
    query = update.callback_query
    await query.answer()
    user_answer = query.data.split("quiz_answer_")[1]
    current_quiz = context.user_data.get("current_quiz")
    user_telegram_id = query.effective_user.id
    user = get_user(user_telegram_id)
    language = user[3]
    
    if not user:
        await query.edit_message_text(get_text(user_telegram_id, 'start_first'))
        return

    correct_answer = current_quiz[7] if language == 'English' else current_quiz[8]

    if current_quiz and user_answer == correct_answer:
        message_text = get_text(user_telegram_id, 'correct')
        progress = json.loads(user[6])
        progress["correct_answers"] = progress.get("correct_answers", 0) + 1
        update_user_progress(user_telegram_id, "correct_answers", progress["correct_answers"])
        update_user_progress(user_telegram_id, "words_learned", progress.get("words_learned", 0) + 1)
    else:
        message_text = get_text(user_telegram_id, 'incorrect').format(correct_answer)
    
    progress = json.loads(user[6])
    progress["quizzes_completed"] = progress.get("quizzes_completed", 0) + 1
    update_user_progress(user_telegram_id, "quizzes_completed", progress["quizzes_completed"])
    
    message_text += get_text(user_telegram_id, 'main_menu_prompt')
    await query.edit_message_text(message_text, reply_markup=main_menu_keyboard(user_telegram_id))

async def main_menu_callback(update: Update, context) -> None:
    query = update.callback_query
    await query.answer()
    user_telegram_id = query.effective_user.id
    await query.edit_message_text(get_text(user_telegram_id, 'main_menu_prompt'), reply_markup=main_menu_keyboard(user_telegram_id))

async def show_progress(update: Update, context) -> None:
    query = update.callback_query
    await query.answer()
    user_telegram_id = query.effective_user.id
    user = get_user(user_telegram_id)
    if not user:
        await query.edit_message_text(get_text(user_telegram_id, 'start_first'))
        return
    level = user[2]
    progress_data = json.loads(user[6])
    message_text = get_text(user_telegram_id, 'progress_title')
    message_text += get_text(user_telegram_id, 'current_level').format(level) + '\n'
    message_text += get_text(user_telegram_id, 'words_learned').format(progress_data.get('words_learned', 0)) + '\n'
    message_text += get_text(user_telegram_id, 'quizzes_completed').format(progress_data.get('quizzes_completed', 0)) + '\n'
    message_text += get_text(user_telegram_id, 'correct_answers').format(progress_data.get('correct_answers', 0)) + '\n'
    await query.edit_message_text(message_text, parse_mode="Markdown", reply_markup=main_menu_keyboard(user_telegram_id))

def main() -> None:
    TOKEN = os.environ.get("TELEGRAM_BOT_TOKEN")
    if not TOKEN:
        logger.error("TELEGRAM_BOT_TOKEN environment variable not set.")
        return

    init_db()
    application = Application.builder().token(TOKEN).build()

    # Register handlers
    application.add_handler(CommandHandler("start", start))
    application.add_handler(CommandHandler("help", help_command))
    application.add_handler(CallbackQueryHandler(set_language, pattern="^set_lang_"))
    application.add_handler(CallbackQueryHandler(set_level, pattern="^set_level_"))
    application.add_handler(CallbackQueryHandler(main_menu_callback, pattern="^main_menu$"))
    application.add_handler(CallbackQueryHandler(show_vocabulary, pattern="^show_vocabulary$"))
    application.add_handler(CallbackQueryHandler(show_lesson, pattern="^show_lesson$"))
    application.add_handler(CallbackQueryHandler(start_quiz, pattern="^start_quiz$"))
    application.add_handler(CallbackQueryHandler(check_quiz_answer, pattern="^quiz_answer_"))
    application.add_handler(CallbackQueryHandler(show_progress, pattern="^show_progress$"))
    application.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, lambda u, c: None))

    # Run the bot
    application.run_polling(allowed_updates=Update.ALL_TYPES)

if __name__ == "__main__":
    main()
