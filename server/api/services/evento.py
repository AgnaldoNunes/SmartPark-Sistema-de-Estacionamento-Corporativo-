from datetime import datetime
from ..models import Usuario, Veiculo
from ..utils.mongo_utils import get_mongo_db
from .reserva import criar_reserva
from django.core.exceptions import ObjectDoesNotExist
from api.models import Reserva
from api.models import FilaDeEspera, Notificacao
from django.utils import timezone

def criar_evento(titulo, responsavel_cpf, data_hora, participantes=None):
    db = get_mongo_db()

    if isinstance(data_hora, str):
        data_hora = datetime.fromisoformat(data_hora)

    if not Usuario.objects.filter(cpf=responsavel_cpf).exists():
        raise ValueError("Responsável não encontrado")
    
    responsavel = Usuario.objects.get(cpf=responsavel_cpf)
    veiculo_responsavel = Veiculo.objects.filter(usuario=responsavel).first()
    if not veiculo_responsavel:
        raise ValueError("Veículo do responsável não encontrado")

    total_vagas = 1 + (len(participantes) if participantes else 0)

    evento = {
        "titulo": titulo,
        "data_hora": data_hora,
        "responsavel_cpf": responsavel_cpf,
        "vagas_reservadas": total_vagas,
        "participantes": participantes or [],
        "metadata": {
            "data_criacao": datetime.now().isoformat(),
            "status": "pendente"
        }
    }

    result = db.eventos.insert_one(evento)
    evento_id = str(result.inserted_id)

    reserva_resp = criar_reserva(responsavel, veiculo_responsavel, data=data_hora.date(), tipo='eventual', evento_id=evento_id)

    if participantes:
        for p in participantes:
            cpf = p["cpf"]
            try:
                usuario = Usuario.objects.get(cpf=cpf)
                veiculo = Veiculo.objects.filter(usuario=usuario).first()
                if not veiculo:
                    continue
                reserva_part = criar_reserva(usuario, veiculo, data=data_hora.date(), tipo='eventual', evento_id=evento_id)
            except ObjectDoesNotExist:
                continue


    return evento_id


from api.services.mapa import atualizar_vaga


def incluir_placa_participantes(evento):
    participantes_com_placa = []
    for p in evento.get('participantes', []):
        cpf = p.get('cpf')
        veiculo = Veiculo.objects.filter(usuario__cpf=cpf).first()
        placa = veiculo.placa if veiculo else ''
        participantes_com_placa.append({
            'cpf': cpf,
            'placa_veiculo': placa
        })
    evento['participantes'] = participantes_com_placa
    return evento


def cancelar_reservas_do_evento(evento_id):
    reservas = Reserva.objects.filter(evento_id=evento_id)
    for reserva in reservas:
        reserva.status = 'cancelada'
        if reserva.vaga:
            reserva.vaga.status = 'disponivel'
            reserva.vaga.save()
            # Atualiza a vaga no Redis: volta para 'disponivel', mantém tipo, data e vaga_id
            data_str = reserva.data.strftime('%Y-%m-%d')
            atualizar_vaga(
                reserva.vaga.localizacao,
                data_str,
                {
                    "status": "disponivel",
                    "tipo": reserva.vaga.tipo,
                    "data": data_str,
                    "vaga_id": reserva.vaga.localizacao,
                    "placa": None,
                    "cpf": None,
                    "hora_entrada": None
                }
            )
        reserva.save()
        if reserva.credencial:
            reserva.credencial.status = 'desativado'
            reserva.credencial.save()

    filas = FilaDeEspera.objects.filter(
        evento_id=evento_id,
        status='aguardando' 
    )

    for fila in filas:
        fila.status = 'cancelada'
        fila.save()
        
        Notificacao.objects.create(
            tipo='evento_cancelado',
            mensagem=f'A fila de espera para o evento foi cancelada porque o evento foi encerrado.',
            data_hora=timezone.now(),
            usuario=fila.usuario
        )
    
    return {
        'reservas_canceladas': reservas.count(),
        'filas_canceladas': filas.count()
    }


def concluir_reservas_do_evento(evento_id):
    reservas = Reserva.objects.filter(evento_id=evento_id, status='ativa')
    for reserva in reservas:
        reserva.status = 'concluida'
        if reserva.vaga:
            reserva.vaga.status = 'disponivel'
            reserva.vaga.save()
            # Atualiza a vaga no Redis para disponível
            data_str = reserva.data.strftime('%Y-%m-%d')
            atualizar_vaga(
                reserva.vaga.localizacao,
                data_str,
                {
                    "status": "disponivel",
                    "tipo": reserva.vaga.tipo,
                    "data": data_str,
                    "vaga_id": reserva.vaga.localizacao,
                    "placa": None,
                    "cpf": None,
                    "hora_entrada": None
                }
            )
        reserva.save()
        if reserva.credencial:
            reserva.credencial.status = 'desativado'
            reserva.credencial.save()

    filas = FilaDeEspera.objects.filter(
        evento_id=evento_id,
        status='aguardando' 
    )

    for fila in filas:
        fila.status = 'cancelada'
        fila.save()
        
        Notificacao.objects.create(
            tipo='evento_cancelado',
            mensagem=f'A fila de espera para o evento foi cancelada porque o evento foi encerrado.',
            data_hora=timezone.now(),
            usuario=fila.usuario
        )
    
    return {
        'reservas_canceladas': reservas.count(),
        'filas_canceladas': filas.count()
    }
