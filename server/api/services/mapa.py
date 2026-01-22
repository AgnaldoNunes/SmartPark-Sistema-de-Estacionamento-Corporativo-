import json
from api.utils.redis_client import redis_client

STATUS_VALIDOS = {"disponivel", "ocupada", "bloqueada"}
TIPOS_VALIDOS = {"convencional", "eletrica", "preferencial"}

def criar_vaga(vaga_id, data, status, tipo, placa=None, cpf=None, hora_entrada=None):
    if status not in STATUS_VALIDOS:
        raise ValueError(f"Status inválido: '{status}'. Status válidos: {STATUS_VALIDOS}")
    if tipo not in TIPOS_VALIDOS:
        raise ValueError(f"Tipo inválido: '{tipo}'. Tipos válidos: {TIPOS_VALIDOS}")

    key = f"vaga:{data}:{vaga_id}"
    data_dict = {
        "status": status,
        "tipo": tipo,
        "placa": placa,
        "cpf": cpf,
        "hora_entrada": hora_entrada,
        "data": data,
        "vaga_id": vaga_id
    }
    redis_client.set(key, json.dumps(data_dict))

def ler_vaga(vaga_id, data):
    key = f"vaga:{data}:{vaga_id}"
    dados = redis_client.get(key)
    return json.loads(dados) if dados else None


def atualizar_vaga(vaga_id, data, novos_dados):
    key = f"vaga:{data}:{vaga_id}"
    # Atualiza ou cria os dados no Redis para o dia/vaga
    redis_client.set(key, json.dumps(novos_dados))


def deletar_vaga(vaga_id, data):
    key = f"vaga:{data}:{vaga_id}"
    redis_client.delete(key)

def listar_vagas_dia(data):
    pattern = f"vaga:{data}:*"
    chaves = redis_client.keys(pattern)
    vagas = []
    for chave in chaves:
        dados = redis_client.get(chave)
        if dados:
            vagas.append(json.loads(dados))
    return vagas

def listar_todos_registros_mapa():
    """
    Retorna todos os registros do mapa salvos no Redis (todas datas, todas vagas).
    """
    registros = []
    for key in redis_client.scan_iter(match="vaga:*:*"):
        dado = redis_client.get(key)
        if dado:
            registro = json.loads(dado)
            partes = key.decode().split(':') if isinstance(key, bytes) else key.split(':')
            # partes = ['vaga', '2024-06-22', 'A1'] 
            registro['data'] = partes[1]
            registro['vaga_id'] = partes[2]
            registros.append(registro)
    return registros
