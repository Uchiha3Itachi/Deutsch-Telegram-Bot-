import sqlite3
import json
from database import init_db

DATABASE_NAME = 'german_learning.db'

def populate_db():
    init_db()
    conn = sqlite3.connect(DATABASE_NAME)
    cursor = conn.cursor()

    # Clear existing data
    cursor.execute("DELETE FROM vocabulary")
    cursor.execute("DELETE FROM lessons")
    cursor.execute("DELETE FROM quizzes")
    conn.commit()

    # --- Vocabulary Data ---
    vocabulary_data = [
        # Beginner Vocabulary
        ('Beginner', 'Alphabet', 'A', 'A', 'ألف', 'Das ist der Buchstabe A.', 'Ah'),
        ('Beginner', 'Alphabet', 'B', 'B', 'باء', 'Das ist der Buchstabe B.', 'Beh'),
        ('Beginner', 'Numbers', 'Eins', 'One', 'واحد', 'Ich habe eins.', 'Ayns'),
        ('Beginner', 'Numbers', 'Zwei', 'Two', 'اثنان', 'Ich habe zwei.', 'Tsvy'),
        ('Beginner', 'Numbers', 'Drei', 'Three', 'ثلاثة', 'Ich habe drei.', 'Dry'),
        ('Beginner', 'Greetings', 'Hallo', 'Hello', 'مرحباً', 'Hallo, wie geht es dir?', 'Hah-loh'),
        ('Beginner', 'Greetings', 'Tschüss', 'Bye', 'مع السلامة', 'Tschüss, bis bald!', 'Choos'),
        ('Beginner', 'Greetings', 'Danke', 'Thank you', 'شكراً', 'Danke schön!', 'Dahn-keh shurn'),
        ('Beginner', 'Greetings', 'Bitte', 'Please / You are welcome', 'من فضلك / عفواً', 'Bitte schön!', 'Bih-teh shurn'),
        ('Beginner', 'Colors', 'Rot', 'Red', 'أحمر', 'Das Auto ist rot.', 'Roht'),
        ('Beginner', 'Colors', 'Blau', 'Blue', 'أزرق', 'Der Himmel ist blau.', 'Blow'),
        ('Beginner', 'Days', 'Montag', 'Monday', 'الاثنين', 'Heute ist Montag.', 'Mohn-tahg'),
        ('Beginner', 'Days', 'Dienstag', 'Tuesday', 'الثلاثاء', 'Morgen ist Dienstag.', 'Deens-tahg'),
        ('Beginner', 'Phrases', 'Ja', 'Yes', 'نعم', 'Ja, das ist richtig.', 'Yah'),
        ('Beginner', 'Phrases', 'Nein', 'No', 'لا', 'Nein, das ist falsch.', 'Nine'),
        ('Beginner', 'Phrases', 'Ich bin...', 'I am...', 'أنا...', 'Ich bin müde.', 'Ikh bin...'),

        # A1 Vocabulary
        ('A1', 'Greetings', 'Guten Morgen', 'Good morning', 'صباح الخير', 'Guten Morgen, Frau Müller.', 'Goo-ten Mor-gen'),
        ('A1', 'Basics', 'Ja', 'Yes', 'نعم', 'Ja, das stimmt.', 'Yah'),
        ('A1', 'Basics', 'Nein', 'No', 'لا', 'Nein, danke.', 'Nine'),
        ('A1', 'Basics', 'Bitte', 'Please / You are welcome', 'من فضلك / عفواً', 'Ein Wasser, bitte.', 'Bih-teh'),
        ('A1', 'Basics', 'Danke', 'Thank you', 'شكراً', 'Danke für deine Hilfe.', 'Dahn-keh'),
        ('A1', 'Numbers', 'Eins', 'One', 'واحد', 'Ich habe ein Buch.', 'Ayns'),
        ('A1', 'Numbers', 'Zwei', 'Two', 'اثنان', 'Wir sind zwei Personen.', 'Tsvy'),
        ('A1', 'Numbers', 'Drei', 'Three', 'ثلاثة', 'Er hat drei Kinder.', 'Dry'),
        ('A1', 'Food', 'Apfel', 'Apple', 'تفاح', 'Der Apfel ist rot.', 'Ahp-fel'),
        ('A1', 'Food', 'Brot', 'Bread', 'خبز', 'Ich esse Brot.', 'Broht'),
        ('A1', 'Food', 'Wasser', 'Water', 'ماء', 'Ich trinke Wasser.', 'Vah-ser'),
        
        # A2
        ('A2', 'Travel', 'Bahnhof', 'Train station', 'محطة قطار', 'Wo ist der Bahnhof?', 'Bahn-hohf'),
        ('A2', 'Travel', 'Fahrkarte', 'Ticket', 'تذكرة', 'Ich brauche eine Fahrkarte.', 'Fahr-kar-teh'),
        ('A2', 'Travel', 'Flughafen', 'Airport', 'مطار', 'Wir fahren zum Flughafen.', 'Floog-hah-fen'),
        ('A2', 'Work', 'Arbeit', 'Work', 'عمل', 'Ich gehe zur Arbeit.', 'Ar-byt'),
        ('A2', 'Work', 'Büro', 'Office', 'مكتب', 'Mein Büro ist groß.', 'Bue-roh'),
        ('A2', 'Work', 'Kollege', 'Colleague', 'زميل', 'Das ist mein Kollege.', 'Ko-leh-geh'),
        
        # B1
        ('B1', 'Environment', 'Umwelt', 'Environment', 'بيئة', 'Wir müssen die Umwelt schützen.', 'Oom-velt'),
        ('B1', 'Environment', 'Müll', 'Garbage', 'قمامة', 'Trennen Sie den Müll.', 'Muel'),
        ('B1', 'Health', 'Krankenhaus', 'Hospital', 'مستشفى', 'Er liegt im Krankenhaus.', 'Krahn-ken-hows'),
        ('B1', 'Health', 'Apotheke', 'Pharmacy', 'صيدلية', 'Wo ist die nächste Apotheke?', 'Ah-po-teh-keh'),
        
        # B2
        ('B2', 'Politics', 'Regierung', 'Government', 'حكومة', 'Die Regierung hat ein neues Gesetz verabschiedet.', 'Reh-gee-roong'),
        ('B2', 'Economy', 'Wirtschaft', 'Economy', 'اقتصاد', 'Die Wirtschaft wächst dieses Jahr.', 'Virt-shahft'),
        
        # C1
        ('C1', 'Abstract', 'Herausforderung', 'Challenge', 'تحدي', 'Das ist eine große Herausforderung.', 'Heh-rows-for-deh-roong'),
        ('C1', 'Abstract', 'Zusammenhang', 'Context / Connection', 'سياق / ارتباط', 'In diesem Zusammenhang ist das wichtig.', 'Tsoo-zahm-en-hahng')
    ]

    cursor.executemany(
        "INSERT INTO vocabulary (level, category, german_word, english_meaning, arabic_meaning, example_sentence, pronunciation_tip) VALUES (?, ?, ?, ?, ?, ?, ?)",
        vocabulary_data
    )

    # --- Lessons Data ---
    lessons_data = [
        # Beginner Lessons
        ('Beginner', 'Alphabet', 'The German Alphabet', 'الأبجدية الألمانية', 'The German alphabet has 26 letters, just like English, but also includes four special characters: Ä, Ö, Ü, and ß. Learn to pronounce each letter and special character.', 'تتكون الأبجدية الألمانية من 26 حرفًا، تمامًا مثل الإنجليزية، ولكنها تتضمن أيضًا أربعة أحرف خاصة: Ä، Ö، Ü، و ß. تعلم نطق كل حرف وحرف خاص.'),
        ('Beginner', 'Numbers', 'Numbers 1-10', 'الأرقام 1-10', 'Learn to count from one to ten in German: eins, zwei, drei, vier, fünf, sechs, sieben, acht, neun, zehn.', 'تعلم العد من واحد إلى عشرة بالألمانية: eins, zwei, drei, vier, fünf, sechs, sieben, acht, neun, zehn.'),
        ('Beginner', 'Greetings', 'Basic Greetings', 'التحيات الأساسية', 'Common greetings include: Hallo (Hello), Guten Morgen (Good morning), Guten Tag (Good day), Guten Abend (Good evening), Gute Nacht (Good night), Tschüss (Bye), Auf Wiedersehen (Goodbye).', 'تشمل التحيات الشائعة: Hallo (مرحباً), Guten Morgen (صباح الخير), Guten Tag (يوم سعيد), Guten Abend (مساء الخير), Gute Nacht (ليلة سعيدة), Tschüss (إلى اللقاء), Auf Wiedersehen (مع السلامة).'),
        ('Beginner', 'Colors', 'Basic Colors', 'الألوان الأساسية', 'Learn basic colors: Rot (Red), Blau (Blue), Grün (Green), Gelb (Yellow), Schwarz (Black), Weiß (White).', 'تعلم الألوان الأساسية: Rot (أحمر), Blau (أزرق), Grün (أخضر), Gelb (أصفر), Schwarz (أسود), Weiß (أبيض).'),
        ('Beginner', 'Days', 'Days of the Week', 'أيام الأسبوع', 'Learn the days of the week: Montag (Monday), Dienstag (Tuesday), Mittwoch (Wednesday), Donnerstag (Thursday), Freitag (Friday), Samstag (Saturday), Sonntag (Sunday).', 'تعلم أيام الأسبوع: Montag (الاثنين), Dienstag (الثلاثاء), Mittwoch (الأربعاء), Donnerstag (الخميس), Freitag (الجمعة), Samstag (السبت), Sonntag (الأحد).'),

        # A1 Lessons
        ('A1', 'Grammar', 'Personal Pronouns', 'الضمائر الشخصية', 'In German, the personal pronouns are: ich (I), du (you, informal), er (he), sie (she), es (it), wir (we), ihr (you all), sie (they), Sie (you, formal).', 'في الألمانية، الضمائر الشخصية هي: ich (أنا), du (أنت، غير رسمي), er (هو), sie (هي), es (هو/هي، للمحايد), wir (نحن), ihr (أنتم), sie (هم), Sie (أنت، رسمي).'),
        ('A1', 'Grammar', 'Verb "sein" (to be)', 'الفعل "sein" (يكون)', 'The verb "sein" is irregular: ich bin, du bist, er/sie/es ist, wir sind, ihr seid, sie/Sie sind.', 'الفعل "sein" غير منتظم: ich bin (أنا أكون), du bist (أنت تكون), er/sie/es ist (هو/هي/هو/هي يكون/تكون), wir sind (نحن نكون), ihr seid (أنتم تكونون), sie/Sie sind (هم/أنت تكونون).'),
        
        # A2 Lessons
        ('A2', 'Grammar', 'Modal Verbs', 'الأفعال المساعدة', 'Common modal verbs: können (can), müssen (must), wollen (want), sollen (should), dürfen (may), mögen (like). They usually push the main verb to the end of the sentence.', 'الأفعال المساعدة الشائعة: können (يستطيع), müssen (يجب), wollen (يريد), sollen (ينبغي), dürfen (يسمح), mögen (يحب). عادة ما تدفع الفعل الرئيسي إلى نهاية الجملة.'),
        
        # B1 Lessons
        ('B1', 'Grammar', 'Relative Clauses', 'الجمل الوصلية', 'Relative clauses give more information about a noun. They start with a relative pronoun (der, die, das) and the conjugated verb goes to the end of the clause.', 'الجمل الوصلية تعطي معلومات إضافية عن الاسم. تبدأ بضمير وصل (der, die, das) ويذهب الفعل المصرف إلى نهاية الجملة الفرعية.'),
        
        # B2 Lessons
        ('B2', 'Grammar', 'Subjunctive II (Konjunktiv II)', 'صيغة الشرط الثانية (Konjunktiv II)', 'Used for hypothetical situations, wishes, and polite requests. Example: "Ich hätte gern ein Wasser" (I would like a water).', 'تستخدم للحالات الافتراضية، الأمنيات، والطلبات المهذبة. مثال: "Ich hätte gern ein Wasser" (أود الحصول على ماء).'),
        
        # C1 Lessons
        ('C1', 'Grammar', 'Nominalization', 'الاسمية', 'Turning verbs or adjectives into nouns, often used in formal or academic writing. Example: "Das Lesen" (Reading) from "lesen" (to read).', 'تحويل الأفعال أو الصفات إلى أسماء، وغالبًا ما يستخدم في الكتابة الرسمية أو الأكاديمية. مثال: "Das Lesen" (القراءة) من "lesen" (يقرأ).')
    ]

    cursor.executemany(
        "INSERT INTO lessons (level, category, title_english, title_arabic, content_english, content_arabic) VALUES (?, ?, ?, ?, ?, ?)",
        lessons_data
    )

    # --- Quizzes Data ---
    quizzes_data = [
        # Beginner Quizzes
        ('Beginner', 'Alphabet', 'Which letter is pronounced as "Ah"?', 'أي حرف ينطق "آه"؟', json.dumps(['A', 'B', 'C', 'D']), json.dumps(['A', 'B', 'C', 'D']), 'A', 'A'),
        ('Beginner', 'Numbers', 'What is "Zwei" in English?', 'ماذا تعني "Zwei" بالإنجليزية؟', json.dumps(['One', 'Two', 'Three', 'Four']), json.dumps(['واحد', 'اثنان', 'ثلاثة', 'أربعة']), 'Two', 'اثنان'),
        ('Beginner', 'Greetings', 'How do you say "Thank you" in German?', 'كيف تقول "شكراً" بالألمانية؟', json.dumps(['Hallo', 'Tschüss', 'Danke', 'Bitte']), json.dumps(['مرحباً', 'مع السلامة', 'شكراً', 'من فضلك']), 'Danke', 'شكراً'),
        ('Beginner', 'Colors', 'What color is "Rot"?', 'ما هو لون "Rot"؟', json.dumps(['Blue', 'Green', 'Red', 'Yellow']), json.dumps(['أزرق', 'أخضر', 'أحمر', 'أصفر']), 'Red', 'أحمر'),
        ('Beginner', 'Days', 'Which day is "Montag"?', 'أي يوم هو "Montag"؟', json.dumps(['Tuesday', 'Wednesday', 'Monday', 'Thursday']), json.dumps(['الثلاثاء', 'الأربعاء', 'الاثنين', 'الخميس']), 'Monday', 'الاثنين'),

        # A1 Quizzes
        ('A1', 'Vocabulary', 'What does "Wasser" mean?', 'ماذا تعني "Wasser"؟', json.dumps(['Bread', 'Water', 'Apple', 'Milk']), json.dumps(['خبز', 'ماء', 'تفاح', 'حليب']), 'Water', 'ماء'),
        ('A1', 'Vocabulary', 'How do you say "Hello" in German?', 'كيف تقول "مرحباً" بالألمانية؟', json.dumps(['Tschüss', 'Bitte', 'Hallo', 'Danke']), json.dumps(['مع السلامة', 'من فضلك', 'مرحباً', 'شكراً']), 'Hallo', 'مرحباً'),
        ('A1', 'Grammar', 'Fill in the blank: Ich ___ müde. (I am tired)', 'املأ الفراغ: Ich ___ müde. (أنا متعب)', json.dumps(['bin', 'bist', 'ist', 'sind']), json.dumps(['bin', 'bist', 'ist', 'sind']), 'bin', 'bin'),
        
        # A2 Quizzes
        ('A2', 'Vocabulary', 'What is the German word for "Train station"?', 'ما هي الكلمة الألمانية لـ "محطة قطار"؟', json.dumps(['Flughafen', 'Bahnhof', 'Büro', 'Arbeit']), json.dumps(['مطار', 'محطة قطار', 'مكتب', 'عمل']), 'Bahnhof', 'محطة قطار'),
        ('A2', 'Grammar', 'Which modal verb means "must"?', 'أي فعل مساعد يعني "يجب"؟', json.dumps(['können', 'wollen', 'müssen', 'dürfen']), json.dumps(['يستطيع', 'يريد', 'يجب', 'يسمح']), 'müssen', 'يجب'),
        
        # B1 Quizzes
        ('B1', 'Vocabulary', 'What does "Apotheke" mean?', 'ماذا تعني "Apotheke"؟', json.dumps(['Hospital', 'Pharmacy', 'Doctor', 'Medicine']), json.dumps(['مستشفى', 'صيدلية', 'طبيب', 'دواء']), 'Pharmacy', 'صيدلية'),
        ('B1', 'Grammar', 'Where does the conjugated verb go in a relative clause?', 'أين يذهب الفعل المصرف في الجملة الوصلية؟', json.dumps(['First position', 'Second position', 'End of the clause', 'Before the subject']), json.dumps(['الموضع الأول', 'الموضع الثاني', 'نهاية الجملة الفرعية', 'قبل الفاعل']), 'End of the clause', 'نهاية الجملة الفرعية'),
        
        # B2 Quizzes
        ('B2', 'Vocabulary', 'What is the German word for "Government"?', 'ما هي الكلمة الألمانية لـ "حكومة"؟', json.dumps(['Wirtschaft', 'Regierung', 'Gesellschaft', 'Politik']), json.dumps(['اقتصاد', 'حكومة', 'مجتمع', 'سياسة']), 'Regierung', 'حكومة'),
        
        # C1 Quizzes
        ('C1', 'Vocabulary', 'What does "Herausforderung" mean?', 'ماذا تعني "Herausforderung"؟', json.dumps(['Opportunity', 'Challenge', 'Requirement', 'Development']), json.dumps(['فرصة', 'تحدي', 'متطلب', 'تطوير']), 'Challenge', 'تحدي')
    ]

    cursor.executemany(
        "INSERT INTO quizzes (level, category, question_english, question_arabic, options_english, options_arabic, correct_answer_english, correct_answer_arabic) VALUES (?, ?, ?, ?, ?, ?, ?, ?)",
        quizzes_data
    )

    conn.commit()
    conn.close()
    print("Database populated successfully!")

if __name__ == '__main__':
    populate_db()
