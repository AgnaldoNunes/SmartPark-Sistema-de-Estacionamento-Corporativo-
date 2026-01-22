from datetime import datetime
from django.utils import timezone
from api.models import Reserva, Credencial, Notificacao, FilaDeEspera, Vaga, Veiculo
from .recibo import criar_recibo
from api.services.mapa import atualizar_vaga

from api.services.mapa import ler_vaga, atualizar_vaga

def criar_reserva(usuario, veiculo, data, tipo, vaga=None, evento_id=None):
    entrada = None 
    saida = None

    if isinstance(data, str):
        data = datetime.strptime(data, "%Y-%m-%d").date()
    data_str = data.strftime("%Y-%m-%d")

    if vaga:
        if isinstance(vaga, str):
            try:
                vaga_obj = Vaga.objects.get(localizacao=vaga)
            except Vaga.DoesNotExist:
                return None
        else:
            vaga_obj = vaga

        # Agora verifica o status no REDIS (não mais no SQL!)
        vaga_redis = ler_vaga(vaga_obj.localizacao, data_str)
        if vaga_redis and vaga_redis.get('status', 'disponivel') != 'disponivel':
            return None
    else:

        vaga_obj = None
        # procura a primeira vaga disponivel
        for v in Vaga.objects.all():
            vaga_redis = ler_vaga(v.localizacao, data_str)
            if not vaga_redis or vaga_redis.get('status', 'disponivel') == 'disponivel':
                vaga_obj = v
                break

        if vaga_obj is None:
            # Nenhuma vaga disponível: inserir usuário na fila de espera
            FilaDeEspera.objects.create(
                prioridade=getattr(usuario, 'prioridade', 0) or 0,
                data_hora=timezone.localtime(),
                status='aguardando',
                usuario=usuario,
                data_reserva=data,
                evento_id=evento_id
            )
            Notificacao.objects.create(
                tipo='fila_de_espera',
                mensagem='Estacionamento cheio. Você foi adicionado à fila de espera.',
                data_hora=timezone.localtime(),
                usuario=usuario
            )
            return None


    credencial = Credencial.objects.create(
        data_emissao=timezone.localtime(),
        data_expiracao=saida,
        status='ativo',
        qrcode='https://example.com/qrcode123'
    )

    reserva = Reserva.objects.create(
        data_hora_entrada=entrada,
        data_hora_saida=saida,
        data=data,
        tipo=tipo,
        usuario=usuario,
        veiculo=veiculo,
        vaga=vaga_obj,
        credencial=credencial,
        evento_id=evento_id,
        status='ativa'
    )

    # Atualiza apenas no Redis:
    atualizar_vaga(
        vaga_obj.localizacao,
        data_str,
        {
            "status": "ocupada",
            "placa": veiculo.placa,
            "cpf": usuario.cpf,
            "hora_entrada": reserva.data_hora_entrada.isoformat() if reserva.data_hora_entrada else None,
            "tipo": vaga_obj.tipo,
            "data": data_str,
            "vaga_id": vaga_obj.localizacao
        }
    )

    Notificacao.objects.create(
        tipo='reserva',
        mensagem='Sua reserva foi confirmada com sucesso.',
        data_hora=timezone.localtime(),
        usuario=usuario,
        reserva=reserva
    )

    if getattr(usuario, "tipo", "").lower() == "visitante":
        criar_recibo(
            valor=50.00,
            data_hora=timezone.localtime().isoformat(),
            status="pendente",
            metodo_pagamento=None,
            data_pagamento=None,
            visitante={
                "cpf": usuario.cpf,
                "nome": usuario.nome,
                "veiculo_placa": veiculo.placa
            },
            responsavel_emissor="sistema_automatico",
            evento={
                "evento_id": evento_id,
                "titulo": "Reserva de evento" 
            }
        )

    return reserva

from datetime import datetime
from django.utils import timezone
from api.models import FilaDeEspera, Veiculo
from api.services.mapa import atualizar_vaga, ler_vaga
from api.services.reserva import criar_reserva
from api.models import Notificacao

def liberar_vaga_e_alocar_fila(vaga, data=None):
    """
    Tenta realocar a vaga para alguém da fila de espera.
    Mantém status, tipo, data e vaga_id no Redis.
    Só muda placa, cpf e hora_entrada para o novo usuário.
    """
    if data is None:
        data = timezone.localdate()
    if isinstance(data, datetime):
        data = data.date()
    data_str = data.strftime("%Y-%m-%d")

    # Busca a próxima pessoa da fila
    fila = FilaDeEspera.objects.filter(status='aguardando').order_by('-prioridade', 'data_hora').first()

    if fila:
        veiculo = Veiculo.objects.filter(usuario=fila.usuario).first()
        if veiculo:
            # Realoca reserva já nessa vaga!
            reserva = criar_reserva(fila.usuario, veiculo, data=fila.data_reserva, tipo='eventual', vaga=vaga)
            if reserva:
                fila.status = 'realizada'
                fila.save()

                # Pega os dados anteriores da vaga para manter status, tipo, etc.
                vaga_redis = ler_vaga(vaga.localizacao, data_str)
                novos_dados = {
                    "status": vaga_redis.get("status", "ocupada") if vaga_redis else "ocupada",
                    "tipo": vaga_redis.get("tipo", vaga.tipo) if vaga_redis else vaga.tipo,
                    "data": data_str,
                    "vaga_id": vaga.localizacao,
                    "placa": veiculo.placa,
                    "cpf": fila.usuario.cpf,
                    "hora_entrada": reserva.data_hora_entrada.isoformat() if reserva.data_hora_entrada else None,
                }
                atualizar_vaga(vaga.localizacao, data_str, novos_dados)

                Notificacao.objects.create(
                    tipo='fila_de_espera',
                    mensagem='Uma vaga foi liberada para você! Sua reserva foi criada.',
                    data_hora=timezone.localtime(),
                    usuario=fila.usuario,
                    reserva=reserva
                )
        else:
            Notificacao.objects.create(
                tipo='erro',
                mensagem='Você não possui veículo cadastrado para criar a reserva.',
                data_hora=timezone.localtime(),
                usuario=fila.usuario
            )
    else:
        # Se ninguém na fila, opcional: deixar status como "disponivel"
        vaga_redis = ler_vaga(vaga.localizacao, data_str)
        novos_dados = {
            "status": vaga_redis.get("status", "disponivel") if vaga_redis else "disponivel",
            "tipo": vaga_redis.get("tipo", vaga.tipo) if vaga_redis else vaga.tipo,
            "data": data_str,
            "vaga_id": vaga.localizacao,
            "placa": None,
            "cpf": None,
            "hora_entrada": None,
        }
        atualizar_vaga(vaga.localizacao, data_str, novos_dados)


def cancelar_filas_por_evento(evento_id):
    filas = FilaDeEspera.objects.filter(
        evento_id=evento_id,
        status='aguardando'
    )
    
    for fila in filas:
        fila.status = 'cancelada'
        fila.save()
        
        Notificacao.objects.create(
            tipo='evento_cancelado',
            mensagem=f'O evento foi cancelado e sua reserva na fila de espera foi cancelada.',
            data_hora=timezone.localtime(),
            usuario=fila.usuario
        )
