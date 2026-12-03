import re

from django import template
from django.utils.html import escape
from django.utils.safestring import mark_safe

register = template.Library()


# Шаблонный фильтр подсветки найденной подстроки в результатах поиска (Ф11)
@register.filter(name='highlight')
def highlight(text, query):
    if not query or not text:
        return text
    text = escape(str(text))
    pattern = re.compile(re.escape(str(query)), re.IGNORECASE)
    return mark_safe(pattern.sub(lambda m: f'<mark>{m.group(0)}</mark>', text))


# Шаблонный фильтр разбиения текста из БД на HTML-абзацы, заголовки и списки
@register.filter(name='paragraphs')
def paragraphs(value):
    if not value:
        return ''
    out = []
    for block in str(value).split('\n'):
        block = block.strip()
        if not block:
            continue
        if block.startswith('## '):
            out.append(f'<h3>{escape(block[3:])}</h3>')
        elif block.startswith('- '):
            out.append(f'<li>{escape(block[2:])}</li>')
        else:
            out.append(f'<p>{escape(block)}</p>')
    html = ''.join(out)
    html = re.sub(r'(<li>.*?</li>)(?!<li>)', r'<ul>\1</ul>', html, flags=re.DOTALL)
    return mark_safe(html)


# Шаблонный тег обновления GET-параметров URL при пагинации с сохранением
@register.simple_tag(takes_context=True)
def query_replace(context, **kwargs):
    query = context['request'].GET.copy()
    for key, value in kwargs.items():
        if value is None or value == '':
            query.pop(key, None)
        else:
            query[key] = value
    return query.urlencode()

@register.filter
def get_item(mapping, key):
    return mapping.get(key) if isinstance(mapping, dict) else ''