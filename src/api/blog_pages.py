import json

from pathlib import Path
from html import escape
from urllib.parse import urljoin, urlsplit

from flask import Response
from bs4 import BeautifulSoup
from markdown_it import MarkdownIt

from api.models import BlogPost
from api.routes import serialize_blog_post


SITE_URL = "https://www.thewomensground.com"
SITE_NAME = "The Women's Ground"


markdown = MarkdownIt(
    "commonmark",
    {
        "html": False,
        "breaks": False
    }
).enable(["table", "strikethrough"])


BLOG_COPY = {
    "es": {
        "title": "Una vida más creativa.",
        "description": (
            "Ideas, reflexiones y herramientas para crear "
            "sin expectativas, jugar sin excusas y disfrutar sin culpa."
        ),
        "back": "Volver al blog",
        "read": "Leer artículo",
        "by": "Por",
        "not_found": "Artículo no encontrado."
    },

    "en": {
        "title": "A more creative life.",
        "description": (
            "Ideas, reflections and tools to create without "
            "expectations, play without excuses and enjoy life without guilt."
        ),
        "back": "Back to the blog",
        "read": "Read article",
        "by": "By",
        "not_found": "Article not found."
    }
}


def get_blog_path(language):

    return "/en/blog" if language == "en" else "/blog"


def safe_image_url(value):

    if not value:
        return None

    absolute = urljoin(SITE_URL, value)

    if urlsplit(absolute).scheme in ("http", "https"):
        return absolute

    return None


def render_blog_page(
    static_file_dir,
    language,
    title,
    description,
    content,
    canonical=None,
    image=None,
    alternates=None,
    schema=None,
    status=200
):

    index_path = Path(static_file_dir) / "index.html"

    html = index_path.read_text(encoding="utf-8")

    soup = BeautifulSoup(html, "html.parser")

    soup.html["lang"] = language

    # TITLE

    if not soup.title:

        soup.head.append(soup.new_tag("title"))

    original_title = soup.title.get_text()

    soup.title["data-twg-default-title"] = original_title

    soup.title.string = title

    # META TAGS

    def set_meta(attribute, name, value):

        if not value:
            return

        existing_tags = soup.head.find_all(
            "meta",
            attrs={attribute: name}
        )

        default_content = None

        if existing_tags:

            default_content = existing_tags[0].get("content")

        for old_tag in existing_tags:
            old_tag.decompose()

        tag = soup.new_tag("meta")

        tag[attribute] = name
        tag["content"] = str(value)
        tag["data-twg-server-seo"] = "true"

        if default_content is not None:

            tag["data-twg-default-content"] = default_content

        soup.head.append(tag)

    set_meta("name", "description", description)

    set_meta(
        "name",
        "robots",
        "index, follow" if status == 200 else "noindex, follow"
    )

    # CANONICAL

    if canonical and status == 200:

        tag = soup.new_tag(
            "link",
            rel="canonical",
            href=urljoin(SITE_URL, canonical)
        )

        tag["data-twg-server-seo"] = "true"

        soup.head.append(tag)

    # HREFLANG

    if alternates and status == 200:

        for lng, alternate_path in alternates.items():

            tag = soup.new_tag(
                "link",
                rel="alternate",
                hreflang=lng,
                href=urljoin(SITE_URL, alternate_path)
            )

            tag["data-twg-server-seo"] = "true"

            soup.head.append(tag)

    # OPEN GRAPH

    set_meta("property", "og:title", title)
    set_meta("property", "og:description", description)
    set_meta("property", "og:site_name", SITE_NAME)

    set_meta(
        "property",
        "og:type",
        "article" if schema else "website"
    )

    set_meta(
        "property",
        "og:locale",
        "en_GB" if language == "en" else "es_ES"
    )

    if canonical:

        set_meta(
            "property",
            "og:url",
            urljoin(SITE_URL, canonical)
        )

    if image:

        set_meta("property", "og:image", image)

    # TWITTER / X

    set_meta(
        "name",
        "twitter:card",
        "summary_large_image" if image else "summary"
    )

    set_meta("name", "twitter:title", title)

    set_meta("name", "twitter:description", description)

    if image:

        set_meta("name", "twitter:image", image)

    # DATOS ESTRUCTURADOS

    if schema and status == 200:

        script = soup.new_tag(
            "script",
            type="application/ld+json",
            id="twg-page-schema"
        )

        script.string = json.dumps(
            schema,
            ensure_ascii=False
        ).replace("<", "\\u003c")

        soup.head.append(script)

    # CONTENIDO HTML VISIBLE

    root = soup.find(id="root")

    root.clear()

    fragment = BeautifulSoup(content, "html.parser")

    for child in list(fragment.contents):

        root.append(child)

    # ESTILOS DEL CONTENIDO INICIAL

    style = soup.new_tag("style")

    style.string = """
        .twg-server-blog {
            max-width: 900px;
            margin: 0 auto;
            padding: 45px 24px;
            color: #40333b;
            font-family: Lora, Georgia, serif;
            line-height: 1.8;
        }

        .twg-server-blog h1,
        .twg-server-blog h2,
        .twg-server-blog h3 {
            font-family: "Playfair Display", Georgia, serif;
            color: #b10e58;
            margin: 25px 0 15px;
        }

        .twg-server-blog a {
            color: #b10e58;
        }

        .twg-server-blog img {
            display: block;
            max-width: 100%;
            height: auto;
            margin: 25px auto;
        }

        .twg-server-blog article {
            margin: 30px 0;
        }

        .twg-server-blog blockquote {
            background: #fce5ed;
            border-left: 4px solid #b10e58;
            padding: 20px;
        }

        .twg-server-blog table {
            display: block;
            overflow-x: auto;
        }
    """

    soup.head.append(style)

    response = Response(
        str(soup),
        status=status,
        mimetype="text/html"
    )

    response.headers["Cache-Control"] = "no-cache"

    return response


def register_blog_pages(app, static_file_dir):

    # =====================================
    # LISTADO DE ARTÍCULOS
    # =====================================

    @app.route("/blog", defaults={"language": "es"})
    @app.route("/en/blog", defaults={"language": "en"})
    def server_blog_index(language):

        copy = BLOG_COPY[language]

        published_column = getattr(
            BlogPost,
            f"published_{language}"
        )

        published_at_column = getattr(
            BlogPost,
            f"published_at_{language}"
        )

        slug_column = getattr(
            BlogPost,
            f"slug_{language}"
        )

        posts = BlogPost.query.filter(
            published_column.is_(True),
            slug_column.isnot(None)
        ).order_by(
            published_at_column.desc(),
            BlogPost.id.desc()
        ).all()

        cards = []

        for post in posts:

            data = serialize_blog_post(post, language)

            path = escape(data["url_path"])
            title = escape(data["title"] or "")
            excerpt = escape(data["excerpt"] or "")
            author = escape(data["author"] or "")

            image_url = safe_image_url(data["image_url"])

            image_html = ""

            if image_url:

                image_html = (
                    f'<a href="{path}">'
                    f'<img src="{escape(image_url)}" '
                    f'alt="{escape(data["image_alt"] or title)}" '
                    f'loading="lazy">'
                    f'</a>'
                )

            cards.append(f"""
                <article>

                    {image_html}

                    <h2>
                        <a href="{path}">{title}</a>
                    </h2>

                    <p>{escape(copy["by"])} {author}</p>

                    <p>{excerpt}</p>

                    <a href="{path}">
                        {escape(copy["read"])}
                    </a>

                </article>
            """)

        articles = "".join(cards)

        content = f"""
            <main class="twg-server-blog">

                <h1>{escape(copy["title"])}</h1>

                <p>{escape(copy["description"])}</p>

                <nav aria-label="Languages">
                    <a href="/blog" hreflang="es">Español</a>
                    ·
                    <a href="/en/blog" hreflang="en">English</a>
                </nav>

                {articles}

            </main>
        """

        return render_blog_page(
            static_file_dir=static_file_dir,
            language=language,
            title=f'{copy["title"]} | {SITE_NAME}',
            description=copy["description"],
            content=content,
            canonical=get_blog_path(language),
            alternates={
                "es": "/blog",
                "en": "/en/blog"
            }
        )

    # =====================================
    # ARTÍCULO INDIVIDUAL
    # =====================================

    @app.route(
        "/blog/<slug>",
        defaults={"language": "es"}
    )
    @app.route(
        "/en/blog/<slug>",
        defaults={"language": "en"}
    )
    def server_blog_article(language, slug):

        copy = BLOG_COPY[language]

        published_column = getattr(
            BlogPost,
            f"published_{language}"
        )

        slug_column = getattr(
            BlogPost,
            f"slug_{language}"
        )

        post = BlogPost.query.filter(
            published_column.is_(True),
            slug_column == slug
        ).first()

        # 404 REAL

        if not post:

            return render_blog_page(
                static_file_dir=static_file_dir,
                language=language,
                title=f'{copy["not_found"]} | {SITE_NAME}',
                description=copy["not_found"],
                content=f"""
                    <main class="twg-server-blog">
                        <h1>{escape(copy["not_found"])}</h1>
                        <a href="{get_blog_path(language)}">
                            {escape(copy["back"])}
                        </a>
                    </main>
                """,
                status=404
            )

        data = serialize_blog_post(
            post,
            language,
            include_content=True
        )

        title = data["title"]
        description = (
            data["meta_description"]
            or data["excerpt"]
            or title
        )

        article_path = data["url_path"]

        article_url = urljoin(
            SITE_URL,
            article_path
        )

        image_url = safe_image_url(
            data["image_url"]
        )

        # MARKDOWN A HTML

        article_html = markdown.render(
            data["content"] or ""
        )

        article_soup = BeautifulSoup(
            article_html,
            "html.parser"
        )

        # El título principal será el único H1

        for heading in article_soup.find_all("h1"):

            heading.name = "h2"

        # TRADUCCIONES

        alternates = {
            language: article_path
        }

        alternate_link = ""

        if data["alternate_url_path"]:

            alternate_language = data["alternate_language"]
            alternate_path = data["alternate_url_path"]

            alternates[alternate_language] = alternate_path

            alternate_label = (
                "Read in English"
                if language == "es"
                else "Leer en español"
            )

            alternate_link = f"""
                <a
                    href="{escape(alternate_path)}"
                    hreflang="{escape(alternate_language)}"
                >
                    {alternate_label}
                </a>
            """

        # IMAGEN PRINCIPAL

        image_html = ""

        if image_url:

            image_html = f"""
                <img
                    src="{escape(image_url)}"
                    alt="{escape(data['image_alt'] or title)}"
                >
            """

        # DATOS ESTRUCTURADOS

        schema = {
            "@context": "https://schema.org",
            "@type": "BlogPosting",

            "headline": title,
            "description": description,
            "datePublished": data["published_at"],
            "dateModified": data["updated_at"],
            "inLanguage": language,

            "author": {
                "@type": "Person",
                "name": data["author"]
            },

            "publisher": {
                "@type": "Organization",
                "name": SITE_NAME,
                "url": SITE_URL,
                "logo": {
                    "@type": "ImageObject",
                    "url": f"{SITE_URL}/logo.webp"
                }
            },

            "mainEntityOfPage": {
                "@type": "WebPage",
                "@id": article_url
            },

            "url": article_url
        }

        if image_url:

            schema["image"] = image_url

        # CONTENIDO DEL ARTÍCULO

        content = f"""
            <main class="twg-server-blog">

                <a href="{get_blog_path(language)}">
                    {escape(copy["back"])}
                </a>

                <article>

                    <header>

                        <h1>{escape(title)}</h1>

                        <p>{escape(data["excerpt"] or "")}</p>

                        <p>
                            {escape(copy["by"])}
                            {escape(data["author"] or "")}
                        </p>

                        <time datetime="{escape(data["published_at"] or "")}">
                            {escape((data["published_at"] or "")[:10])}
                        </time>

                        <p>{alternate_link}</p>

                    </header>

                    {image_html}

                    <div class="twg-article-body">

                        {str(article_soup)}

                    </div>

                </article>

            </main>
        """

        return render_blog_page(
            static_file_dir=static_file_dir,
            language=language,
            title=f'{data["meta_title"] or title} | {SITE_NAME}',
            description=description,
            content=content,
            canonical=article_path,
            image=image_url,
            alternates=alternates,
            schema=schema
        )