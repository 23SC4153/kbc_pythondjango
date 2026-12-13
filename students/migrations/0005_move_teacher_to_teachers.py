from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ("students", "0004_student_user_teacher_user"),
        ("teachers", "0001_initial"),
    ]

    operations = [
        migrations.SeparateDatabaseAndState(
            # The model's table and M2M table remain unchanged; only app ownership moves.
            database_operations=[],
            state_operations=[
                migrations.AlterField(
                    model_name="subject",
                    name="teachers",
                    field=models.ManyToManyField(
                        blank=True,
                        related_name="subjects",
                        to="teachers.teacher",
                    ),
                ),
                migrations.DeleteModel(name="Teacher"),
            ],
        ),
    ]
