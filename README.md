# Of Course

[![Tests](https://github.com/abdallahmsoliman/of-course/actions/workflows/tests.yml/badge.svg)](https://github.com/abdallahmsoliman/of-course/actions/workflows/tests.yml)

**For everybody who wants to learn something, from robots to poetry.**

![The first page of Of Course, with the subjects as books on a shelf](assets/home.png)

**Status:** Online. [Try it live](https://abdallahmsoliman.github.io/of-course/)

**Built with:** JavaScript, HTML, CSS, Python

**My role:** This is my own project. I had the idea, designed it, built it and tested it.

One library with 14,295 courses and textbooks from many platforms, 12,631 of them free. Find the course here, and take it at its own platform.

## What you can do

- Search every subject, also history, art, languages and law
- Choose the price, language, time and level
- See if there is a certificate
- Teachers: find courses that you may use again in your lessons
- Keep courses on your own desk
- Open the same search in Coursera, edX, Udemy and more
- See your next course, and the day you finish it
- Use it in English or in Arabic

## Start it

[Open it online](https://abdallahmsoliman.github.io/of-course/), or download the project and open `code/index.html` in your browser. You need nothing else.

![Courses about robotics](assets/results.png)

## Built on

This project stands on open work. Thank you to the people who made it.

- [Free courses list](https://github.com/EbookFoundation/free-programming-books) of the Free Ebook Foundation (CC BY 4.0): programming courses in many languages, also Arabic and Italian. I changed the form and removed doubles.
- [MIT OpenCourseWare](https://ocw.mit.edu) and [Open Yale Courses](https://oyc.yale.edu): titles and links.
- [Open Textbook Library](https://open.umn.edu/opentextbooks) of the University of Minnesota (CC BY 4.0): 1,930 free university textbooks.
- The public lists of NPTEL, FutureLearn, FUN, Federica, openHPI, iMooX, Mahara-Tech, POK and Microsoft Learn: titles and links.

The idea, the design and the rest of the code are mine.

## How I checked it

17 automatic tests pass. They check how the lists are read, that no course comes twice, the search, and the filters.

To run the tests yourself:

```
cd code
pip install pytest
pytest
node --test
```

## What is missing

Coursera, edX and Udemy do not allow other apps to copy their list, so only a search opens there. Prices and dates change, so check them at the platform. The subject is found by keywords, so sometimes one is wrong.

<details>
<summary><b>More details</b></summary>

### How it works

- `collect.py` reads the open lists and gives every course a subject, a price, a language and a length, when the platform says it.
- `search.js` looks for your words, and puts the best courses first.
- The desk shows one next course. From the hours of the course and your hours each week it finds the day you finish.
- Your desk stays in your own browser.

### Get new courses

```
cd code
python collect.py
```

### Files

| Path | Contents |
|---|---|
| `code/index.html`, `code/style.css`, `code/app.js` | the page |
| `code/search.js` | the search and the filters |
| `code/language.js`, `code/arabic.js` | the Arabic version |
| `code/collect.py` | collects the courses |
| `code/data.js` | the collected courses |
| `code/data/more.json` | platforms and courses, chosen by hand |
| `code/tests/` | tests |

</details>

<div dir="rtl">

## بالعربية

مكتبة واحدة فيها آلاف الدورات من منصات كثيرة. تجد الدورة هنا وتأخذها على منصتها.

- ابحث في كل المواد، حتى التاريخ والفن واللغات والقانون
- اختر السعر واللغة والمدة والمستوى
- للمعلمين: دورات يمكنكم استخدامها في دروسكم
- احتفظ بالدورات على مكتبك
- افتح نفس البحث في Coursera وedX وUdemy وغيرها
- شاهد دورتك التالية ويوم إنهائها
- استخدمه بالإنجليزية أو بالعربية

</div>

## License

The code is MIT, see [LICENSE](LICENSE). The list of the Free Ebook Foundation is CC BY 4.0. The courses belong to their platforms, and every course shows its own licence when it has an open one.

Made by [Abdallah Soliman](https://abdallahmsoliman.github.io/) · [LinkedIn](https://www.linkedin.com/in/abdallah392)
