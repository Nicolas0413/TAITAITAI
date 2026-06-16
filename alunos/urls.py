from django.urls import path
from . import views


urlpatterns = [
    path("", views.pagina_inicial, name="pagina_inicial"),
    path("api/alunos", views.api_alunos, name="api_alunos"),
    path("api/alunos/<int:aluno_id>", views.aluno_detalhe, name="aluno_detalhe"),
    path("api/alunos/<int:aluno_id>/notas", views.api_notas, name="api_notas"),
    path("api/notas/<int:nota_id>", views.remover_nota, name="remover_nota"),
]