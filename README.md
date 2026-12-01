# LLM Wiki לתחזוקת ועד בית

הדוגמה כוללת שלושה נושאים: גג, מעלית וניקיון. [אינדקס הוויקי](wiki/index.md) מפנה לדפי דוגמה שהוכנו ידנית לפי המקורות.

| נתיב | תפקיד |
|---|---|
| [`raw/`](raw/) | מקורות לפי נושא ופרוטוקולים משותפים תחת `raw/meetings/`. |
| [`topics.json`](topics.json) | שמות הנושאים ותבניות נתיבי המקורות לכל נושא, יחסית ל־`raw/`. |
| [`AGENTS.md`](AGENTS.md) | ההנחיות ש־`build` קוראת ושולחת למודל. |
| [`wiki/`](wiki/) | דף ידע לכל נושא, אינדקס ויומן בנייה. |

פרוטוקול אחד מופיע בהגדרות של הגג ושל המעלית. שני הדפים מפנים לאותו קובץ מקור.

## הרצה

נדרשים Python 3.9 ומעלה, מפתח OpenAI API במשתנה הסביבה `OPENAI_API_KEY` ושם מודל הזמין בחשבון במשתנה `WIKI_MODEL`. הפקודה `build` שולחת למודל את מקורות הנושא. הפקודה `ask` שולחת את דף הידע והשאלה.

```bash
python -m pip install -r requirements.txt
python wiki.py build all
python wiki.py build elevator
python wiki.py ask elevator "מה כלול בחוזה השירות?"
python wiki.py ask cleaning "מה עדיין פתוח?"
python wiki.py ask "האם המרזב כבר הוחלף?"
```

גג הוא ברירת המחדל של `build` ושל `ask`. אפשר לשאול גם על סמך דפי הדוגמה המצורפים לפני בנייה מחדש.

כדי להוסיף נושא, מוסיפים לו מקורות תחת `raw/` ורשומה ב־`topics.json`, ומריצים `build` עם שם הנושא. לבנייה מחדש של כל הנושאים מריצים `build all`.

## Open Knowledge Format

תיקיית [`wiki/`](wiki/) היא חבילת [OKF 0.3](https://github.com/open-knowledge-format/open-knowledge-format/blob/main/SPEC.md). בראש האינדקס מופיעה גרסת המפרט, ובראש כל דף ידע מופיעים סוג הדף, הכותרת וקישורים למקורות ב־GitHub. המקורות עצמם נשמרים ב־`raw/`, מחוץ לחבילה.

בכל בנייה פייתון מוסיפה את המטא־דאטה לפי הנושא והקבצים שנשלחו למודל. אפשר לבדוק את החבילה מול המפרט בעזרת סקריפט הוולידציה של OKF. להרצה מתוך תיקיית הפרויקט:

```bash
git clone https://github.com/open-knowledge-format/open-knowledge-format.git ../okf-spec
python ../okf-spec/skills/okf-generate/scripts/validate.py --strict wiki
```
