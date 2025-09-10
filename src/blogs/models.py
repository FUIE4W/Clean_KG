from ckeditor_uploader.fields import RichTextUploadingField
from django.db import models
from django.utils.translation import gettext_lazy as _

from app.models import TimestampedModel
from blogs.media_path import (
    post_image_upload_path,
)


class PostModel(TimestampedModel):
    title = models.CharField(max_length=255, verbose_name=_("Заголовок"))
    slug = models.SlugField(max_length=255, unique=True, verbose_name=_("Слаг"))
    image = models.ImageField(
        verbose_name=_("Изображение"), upload_to=post_image_upload_path, blank=True, null=True
    )
    content = RichTextUploadingField(verbose_name=_("Содержание"))
    published_date = models.DateTimeField(auto_now_add=True, verbose_name=_("Дата публикации"))

    def __str__(self):
        return self.title

    class Meta:
        verbose_name = _("Пост")
        verbose_name_plural = _("Посты")
        db_table = "blog_post"
