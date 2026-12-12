from django.contrib import admin
from .models import Syllabus, Semester, StudyVideo, StudyHandNote
from .models import PreviusPaper, RevisionModel

# Register your models here.

admin.site.register(Syllabus)
admin.site.register(Semester)
admin.site.register(StudyVideo)
admin.site.register(StudyHandNote)
admin.site.register(PreviusPaper)
admin.site.register(RevisionModel)