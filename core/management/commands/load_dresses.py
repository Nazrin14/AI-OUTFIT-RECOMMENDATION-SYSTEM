import os
from django.core.management.base import BaseCommand
from core.models import Dress

class Command(BaseCommand):
    help = "Load dresses"

    def handle(self, *args, **kwargs):

        base_path = "media/dresses"

        for gender in ["male", "female"]:
            for category in ["casual", "party", "traditional"]:

                folder = os.path.join(base_path, gender, category)

                if not os.path.exists(folder):
                    continue

                for file in os.listdir(folder):

                    if file.endswith((".jpg", ".png", ".jpeg")):

                        # detect color
                        if "black" in file:
                            color = "black"
                        elif "blue" in file:
                            color = "blue"
                        elif "red" in file:
                            color = "red"
                        else:
                            color = "dark"

                        Dress.objects.create(
                            name=file,
                            image=f"dresses/{gender}/{category}/{file}",
                            gender=gender,
                            category=category,
                            size="M",
                            color=color
                        )

                        print("Added:", file)

        print("✅ Done")