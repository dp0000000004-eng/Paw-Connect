from django.db import models
from accounts.models import Departments

# Create your models here.


class Semester(models.Model):
    semester = models.SmallIntegerField()

    def __str__(self):
        return f"{self.semester}"


class Syllabus(models.Model):


    branch = models.ForeignKey(
        Departments,
        on_delete = models.CASCADE,
        related_name="dep_branch"  )
    semester = models.ForeignKey(
        Semester,
        on_delete=models.CASCADE,
        related_name="semester_model",
        null=True)
    link = models.URLField()

    def __str__(self):
        return f"{self.link} - {self.semester}"

class StudyVideo(models.Model):
    branch = models.ForeignKey(Departments, on_delete=models.CASCADE, related_name='dept_video')
    semseter = models.ForeignKey(Semester, on_delete=models.CASCADE, related_name='semi_video')
    link = models.JSONField(default=list, blank=True)

    def __str__(self):
        return f"{self.branch} {self.semseter}"


class StudyHandNote(models.Model):
    branch = models.ForeignKey(Departments, on_delete=models.CASCADE, related_name="dept_notes")
    semseter = models.ForeignKey(Semester, on_delete=models.CASCADE, related_name='semi_notes')
    link = models.JSONField(default=list, blank=True)


    def __str__(self):
        return f"{self.branch} - {self.semseter}"


class PreviusPaper(models.Model):
    branch = models.ForeignKey(Departments, on_delete=models.CASCADE, related_name="previusPaper")
    semseter = models.ForeignKey(Semester, on_delete=models.CASCADE, related_name='previusSemi')
    link = models.JSONField(default=list, blank=True)


    def __str__(self):
        return f"{self.branch} - {self.semseter}"

class RevisionModel(models.Model):
    branch = models.ForeignKey(Departments, on_delete=models.CASCADE, related_name="revisionModel")
    semseter = models.ForeignKey(Semester, on_delete=models.CASCADE, related_name='revisionModel')
    link = models.JSONField(default=list, blank=True)


    def __str__(self):
        return f"{self.branch} - {self.semseter}"