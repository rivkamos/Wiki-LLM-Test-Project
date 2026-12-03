# LLM Wiki — גילוי קטגוריות אוטומטי

המערכת קוראת את כל קובצי Markdown תחת `raw/`, נותנת למודל LLM לקבוע בעצמו מהן קטגוריות הידע על סמך התוכן, ומשייכת לכל קטגוריה את המקורות הרלוונטיים. אין צורך להגדיר שמות קטגוריות או תבניות נתיבים מראש.

## זרימת העבודה

1. `build` קוראת את כל מסמכי המקור (גם בתיקיות משנה).
2. המודל מחזיר JSON עם קטגוריות שגילה: slug, כותרת בעברית ורשימת נתיבי המקור. מסמך אחד יכול להשתייך ליותר מקטגוריה אחת.
3. פייתון בודקת שהנתיבים קיימים, שכל מסמך סווג, שהשמות תקינים ושאין קטגוריות כפולות.
4. המודל מייצר דף `wiki/<slug>/overview.md` לכל קטגוריה; נבנים אינדקס ויומן בנייה.
5. המיפוי שנוצר נשמר ב־`wiki/topics.json` ומשמש לשאילתות ולבנייה חוזרת של קטגוריה בודדת.

`topics.json` בתיקיית השורש הוא קובץ מורשת ואינו משמש את הקוד החדש. קטגוריות שנעלמות בבנייה מלאה מוסרות מהאינדקס, ודפי `overview.md` הישנים שלהן מוסרים (אך קבצים אחרים נשמרים). אין שינוי בקבצי המקור.

## הרצה

נדרשים Python 3.10 ומעלה, `OPENAI_API_KEY`, `WIKI_MODEL` וגישה למודל דרך OpenAI API.

```bash
python -m pip install -r requirements.txt
export OPENAI_API_KEY="..."
export WIKI_MODEL="gpt-4.1-mini"

python wiki.py build
python wiki.py build all                 # זהה ל-build
python wiki.py build elevator            # רק אם הקטגוריה התגלתה בעבר
python wiki.py ask "מה עדיין פתוח?"
python wiki.py ask elevator "מה כלול בחוזה השירות?"
```

ה־slug שנוצר נקבע על ידי המודל, ולכן `elevator` הוא דוגמה בלבד. יש לבדוק ב־`wiki/topics.json` מהן הקטגוריות הקיימות אחרי הבנייה הראשונה. `ask` ללא קטגוריה מחפשת בכל דפי הוויקי הזמינים.

## תפקידי קבצים

| נתיב | תפקיד |
|---|---|
| `raw/` | המקורות (Markdown); ללא שינוי |
| `AGENTS.md` | הנחיות ליצירת דפי ידע לכל קטגוריה |
| `wiki.py` | גילוי קטגוריות, בניית דפים ושאלות |
| `wiki/topics.json` | מיפוי קטגוריות ומקורות שנוצר על ידי המודל |
| `wiki/` | דפי ידע, אינדקס ויומן בנייה |

## Open Knowledge Format

התיקייה `wiki/` היא חבילת [OKF 0.3](https://github.com/open-knowledge-format/open-knowledge-format/blob/main/SPEC.md). כל דף ידע מקבל metadata עם כותרת וקישורים למקורות ב־GitHub. ניתן לאמת:

```bash
git clone https://github.com/open-knowledge-format/open-knowledge-format.git ../okf-spec
python ../okf-spec/skills/okf-generate/scripts/validate.py --strict wiki
```
