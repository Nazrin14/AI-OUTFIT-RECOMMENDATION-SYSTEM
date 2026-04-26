import os
from core.models import Dress
from django.conf import settings


def load_dresses():

    base_path = os.path.join(settings.BASE_DIR, 'static', 'dresses')

    for gender in os.listdir(base_path):

        gender_path = os.path.join(base_path, gender)

        if not os.path.isdir(gender_path):
            continue

        for category in os.listdir(gender_path):

            category_path = os.path.join(gender_path, category)

            if not os.path.isdir(category_path):
                continue

            for image in os.listdir(category_path):

                relative_path = f"dresses/{gender}/{category}/{image}"

                if not Dress.objects.filter(image=relative_path).exists():

                    Dress.objects.create(
                        name=image,
                        category=category,
                        image=relative_path
                    )

    print("Dresses loaded correctly")