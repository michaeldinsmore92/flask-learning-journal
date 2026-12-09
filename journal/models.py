"""The database: who can write, what they learned, and how it's tagged.

Everything lives in one SQLite file inside the instance folder, so your
journal stays on your own computer.
"""
import datetime

from peewee import (
    AutoField,
    CharField,
    DateField,
    DateTimeField,
    ForeignKeyField,
    IntegerField,
    Model,
    SqliteDatabase,
    TextField,
    fn,
)
from werkzeug.security import check_password_hash, generate_password_hash

from .text import slugify

# The real file path is filled in by init_db() when the app starts.
db = SqliteDatabase(None)


class BaseModel(Model):
    class Meta:
        database = db


class User(BaseModel):
    id = AutoField()
    username = CharField(max_length=40, unique=True)
    password_hash = CharField(max_length=255)
    created_at = DateTimeField(default=datetime.datetime.now)

    def set_password(self, password):
        self.password_hash = generate_password_hash(password)

    def check_password(self, password):
        return check_password_hash(self.password_hash, password)

    # Flask-Login asks every user object these four questions.
    @property
    def is_authenticated(self):
        return True

    @property
    def is_active(self):
        return True

    @property
    def is_anonymous(self):
        return False

    def get_id(self):
        return str(self.id)


class Entry(BaseModel):
    id = AutoField()
    author = ForeignKeyField(User, backref="entries", on_delete="CASCADE")
    title = CharField(max_length=120)
    slug = CharField(max_length=140, unique=True)
    learned_on = DateField(default=datetime.date.today)
    minutes = IntegerField()
    what_i_learned = TextField()
    resources = TextField(default="")
    created_at = DateTimeField(default=datetime.datetime.now)
    updated_at = DateTimeField(default=datetime.datetime.now)

    @classmethod
    def newest_first(cls, *fields):
        # The id breaks ties when two entries share a date.
        return cls.select(*fields).order_by(cls.learned_on.desc(), cls.id.desc())

    def save(self, *args, **kwargs):
        self.updated_at = datetime.datetime.now()
        if not self.slug:
            self.slug = unique_slug(self.title, Entry, exclude_id=self.id)
        return super().save(*args, **kwargs)

    @property
    def tags(self):
        return (
            Tag.select()
            .join(EntryTag)
            .where(EntryTag.entry == self)
            .order_by(Tag.name)
        )

    @property
    def tag_names(self):
        return ", ".join(tag.name for tag in self.tags)

    def set_tags(self, names):
        """Replace this entry's tags with the ones in `names`."""
        EntryTag.delete().where(EntryTag.entry == self).execute()
        for name in names:
            tag, _ = Tag.get_or_create(
                slug=slugify(name), defaults={"name": name}
            )
            EntryTag.get_or_create(entry=self, tag=tag)
        remove_unused_tags()


class Tag(BaseModel):
    id = AutoField()
    name = CharField(max_length=40)
    slug = CharField(max_length=60, unique=True)


class EntryTag(BaseModel):
    """Connects entries and tags, since one entry can have many tags."""

    entry = ForeignKeyField(Entry, on_delete="CASCADE")
    tag = ForeignKeyField(Tag, on_delete="CASCADE")

    class Meta:
        indexes = ((("entry", "tag"), True),)


ALL_TABLES = [User, Entry, Tag, EntryTag]


def init_db(path):
    """Point the models at a database file and make sure the tables exist."""
    db.init(path, pragmas={"foreign_keys": 1})
    with db.connection_context():
        db.create_tables(ALL_TABLES, safe=True)


def unique_slug(title, model, exclude_id=None):
    """A web address for the title, with -2, -3 and so on added if it's taken."""
    base = slugify(title) or "entry"
    slug, number = base, 2
    while True:
        query = model.select().where(model.slug == slug)
        if exclude_id is not None:
            query = query.where(model.id != exclude_id)
        if not query.exists():
            return slug
        slug = f"{base}-{number}"
        number += 1


def remove_unused_tags():
    """Tags with no entries left don't need to hang around."""
    used = EntryTag.select(EntryTag.tag)
    Tag.delete().where(Tag.id.not_in(used)).execute()


def tags_with_counts():
    return (
        Tag.select(Tag, fn.COUNT(EntryTag.id).alias("entry_count"))
        .join(EntryTag)
        .group_by(Tag)
        .order_by(fn.COUNT(EntryTag.id).desc(), Tag.name)
    )
