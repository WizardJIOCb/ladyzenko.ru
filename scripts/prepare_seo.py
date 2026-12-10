"""Build metadata from the preserved text; never invent publication dates."""
import json
import re
from pathlib import Path
from bs4 import BeautifulSoup

ROOT = Path(__file__).resolve().parents[1]

# Descriptions are based on the visible content of each preserved page.
PAGE_DESCRIPTIONS = {
    "obo_mne": "Биография психолога Людмилы Ладыженко: профессиональный путь, частная практика с 1996 года и подход к работе.",
    "diplom": "Дипломы и сертификаты психолога Людмилы Ладыженко: документы об образовании и профессиональной подготовке.",
    "foto": "Фотогалерея Людмилы Ладыженко: личные фотографии и то, что вдохновляет автора.",
    "video": "Видео, подкасты и интервью психолога Людмилы Ладыженко о важных вопросах жизни.",
    "statii": "Статьи, публикации и заметки психолога Людмилы Ладыженко об отношениях, семье и внутренней жизни.",
    "shkolaotcov": "Описание 13 лекций курса Людмилы Ладыженко «Школа Отцов и заинтересованных родителей».",
    "sckolaotzov": "Лекции курса Людмилы Ладыженко «Школа Отцов и заинтересованных родителей»: видео и ссылки на полные записи.",
    "detskii_rai": "Лекция Людмилы Ладыженко «Детский рай»: размышления о детстве и любви.",
    "umor": "Лекция Людмилы Ладыженко о юморе, фарсе и парадоксах в жизни.",
    "lekciyaprolubov": "Лекция Людмилы Ладыженко «Любовь со стажем и романтика» об отношениях в паре.",
    "lekciya_1": "Первая лекция курса «Школа Отцов и заинтересованных родителей» Людмилы Ладыженко: о привязанности.",
    "lekciya_2": "Вторая лекция курса «Школа Отцов» Людмилы Ладыженко: ребёнок-невидимка, проявленность и внутренняя опора.",
    "lekciya_3": "Третья лекция курса «Школа Отцов» Людмилы Ладыженко: базовые потребности и взросление подростка.",
    "lekciya_4": "Четвёртая лекция курса «Школа Отцов» Людмилы Ладыженко: сексуальность, пол и отношения.",
    "lekciya_5": "Пятая лекция курса «Школа Отцов» Людмилы Ладыженко: этапы взросления и формирования сексуальности с трёх до восемнадцати лет.",
    "lekciya_6": "Шестая лекция курса «Школа Отцов» Людмилы Ладыженко: пол, гендер и влияние семейной истории.",
    "lekciya_8": "Восьмая лекция курса «Школа Отцов» Людмилы Ладыженко: флирт, игра и отношения в паре.",
    "lekciya_9": "Девятая лекция курса «Школа Отцов» Людмилы Ладыженко: ценность человека, стыд и отношения.",
    "lekciya_10": "Десятая лекция курса «Школа Отцов» Людмилы Ладыженко: энергия и новые сценарии жизни.",
    "lekciya_11": "Одиннадцатая лекция курса «Школа Отцов» Людмилы Ладыженко: зачем люди объединяются в пару и как строятся отношения.",
    "lekciya_12": "Двенадцатая лекция курса «Школа Отцов» Людмилы Ладыженко о человеческих связях и отношениях.",
    "lekciya_13": "Заключительная, тринадцатая лекция курса «Школа Отцов» Людмилы Ладыженко: итоги и применение пройденного.",
}

def compact(text):
    return re.sub(r'\s+', ' ', text).strip()

def prepare():
    output = {}
    for page in json.loads((ROOT/'mirror/manifest.json').read_text(encoding='utf-8')):
        b = BeautifulSoup((ROOT/'mirror/pages'/(page['slug']+'.html')).read_text(encoding='utf-8'), 'html.parser')
        heading = b.find('h1')
        headline = compact(heading.get_text(' ', strip=True) if heading else re.sub(r'^Copy of\s+', '', page['title']))
        article = b.select_one('[itemprop=articleBody]')
        body = compact(article.get_text(' ', strip=True)) if article else ''
        desc = b.select_one('meta[name=description]')
        description = compact(desc.get('content','')) if desc else ''
        if article:
            description = body[:200].rsplit(' ',1)[0].rstrip(' ,;:') + ('…' if len(body)>200 else '')
        if not description:
            description = f'{headline}. Материалы психолога Людмилы Ладыженко: статьи, лекции и личный опыт.'
        if page['slug']=='index':
            headline='Психолог Людмила Ивановна Ладыженко'
            description='Психолог Людмила Ладыженко. Частная практика с 1996 года, индивидуальные консультации, авторские статьи и лекции об отношениях, семье и воспитании.'
        description = PAGE_DESCRIPTIONS.get(page['slug'], description)
        image=b.select_one('meta[property="og:image"]')
        if image is None: image=b.select_one('[itemprop=image]')
        date=lambda key: (b.select_one('[itemprop='+key+']') or {}).get('content','')
        output[page['slug']]={
            'path':page['path'],'headline':headline,
            'title': headline if page['slug']=='new' or 'Ладыженко' in headline else headline+' | Людмила Ладыженко',
            'description':description,'article':bool(article),
            'image':image.get('content') or image.get('src','') if image else '/stuff/block-3.jpg',
            'published':date('datePublished'),'modified':date('dateModified'),
        }
    (ROOT/'mirror/seo.json').write_text(json.dumps(output,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    print('Prepared metadata for',len(output),'pages')

if __name__=='__main__': prepare()
