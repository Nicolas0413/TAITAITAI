from django.shortcuts import render

import json
from django.http import JsonResponse
from django.shortcuts import render
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_http_methods
from .models import Aluno, Nota

def pagina_inicial(request):
    return render(request, "index.html")

def _ler_json(request):
    try:
        return json.loads(request.body), None
    except json.JSONDecodeError:
        return None, JsonResponse({"error": "JSON invalido"}, status=400)
    
def _buscar_aluno(aluno_id):
    try:
        return Aluno.objects.prefetch_related("notas").get(pk=aluno_id), None
    except Aluno.DoesNotExist:
        return None, JsonResponse({"erro": "Aluno nao encontrado"}, status=404)
    
@csrf_exempt
@require_http_methods(["GET", "POST"])
def api_alunos(request):
    if request.method == "GET":
        dados = [a.to_dict() for a in Aluno.objects.prefetch_related("notas").all()]
        return JsonResponse(dados, safe=False)
    payload, erro = _ler_json(request)
    if erro:
        return erro
    nome, idade = payload.get("nome"), payload.get("idade")

    if not nome or not isinstance(idade, int):
        return JsonResponse({"error": "Dados invalidos."}, status=400)
    novo = Aluno.objects.create(nome=nome, idade=idade)
    return JsonResponse(novo.to_dict(), status=201)

@csrf_exempt
@require_http_methods(["DELETE", "PATCH"])
def aluno_detalhe(request, aluno_id):
    aluno, erro = _buscar_aluno(aluno_id)
    if erro:
        return erro
    if request.method == "DELETE":
        aluno.delete()
        return JsonResponse({"mensagem": "Aluno removido"})
    payload, erro = _ler_json(request)
    if erro:
        return erro
    if payload.get("nome"):
        aluno.nome = payload["nome"]
    if isinstance(payload.get("idade"), int):
        aluno.idade = payload["idade"]
    aluno.save()
    aluno = Aluno.objects.prefetch_related("notas").get(pk=aluno_id)
    return JsonResponse(aluno.to_dict())

@csrf_exempt
@require_http_methods(["POST"])
def api_notas(request, aluno_id):
    aluno, erro = _buscar_aluno(aluno_id)

    if erro:
        return erro
    payload, erro = _ler_json(request)

    if erro:
        return erro
    valor = payload.get("valor")
    descricao = payload.get("descricao", "")
    
    if not isinstance(valor, (int, float)) or valor < 0 or valor > 10:
        return JsonResponse({"error": "Nota inválida (use 0 a 10)."}, status=400)

    Nota.objects.create(
        aluno=aluno,
        valor=float(valor),
        descricao=str(descricao)[:60],
    )

    aluno = Aluno.objects.prefetch_related("notas").get(pk=aluno_id)
    return JsonResponse(aluno.to_dict(), status=201)

@csrf_exempt
@require_http_methods(["DELETE"])

def remover_nota(request, nota_id):

    try:
        nota = Nota.objects.select_related("aluno").get(pk=nota_id)
    except Nota.DoesNotExist:
        return JsonResponse({"erro": "Nota não encontrada"}, status=404)
    aluno_id = nota.aluno_id
    nota.delete()
    aluno = Aluno.objects.prefetch_related("notas").get(pk=aluno_id)

    return JsonResponse(aluno.to_dict())