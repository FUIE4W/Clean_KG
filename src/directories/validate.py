from django.core.exceptions import ValidationError


def validate_svg(file):
    if not file.name.endswith('.svg'):
        raise ValidationError('File is not an SVG')
