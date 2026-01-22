# scripts/inicializa_redis_vagas.py

import os
import django
import sys

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'server.settings')
django.setup()

from api.models import Vaga
from api.services.mapa import criar_vaga

from datetime import date

def inicializar_vagas_redis(data=None):
    data = data or date.today().isoformat()
    for vaga in Vaga.objects.all():
        # Verifica se já existe no Redis para não sobrescrever
        from api.services.mapa import ler_vaga
        if ler_vaga(vaga.localizacao, data) is None:
            criar_vaga(
                vaga_id=vaga.localizacao,
                data=data,
                status='disponivel',
                tipo=vaga.tipo,
                placa=None,
                cpf=None,
                hora_entrada=None
            )
    print(f"Vagas do SQL copiadas para Redis (data={data})")

if __name__ == '__main__':
    inicializar_vagas_redis()
