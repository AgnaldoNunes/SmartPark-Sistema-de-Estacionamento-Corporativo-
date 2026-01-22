from django.test import TestCase
from django.core.exceptions import ValidationError  # Usado para erros de validação no modelo
from django.db import IntegrityError                # Usado para erros em nível de banco (ex: UNIQUE, FK)
from django.utils import timezone
from datetime import timedelta
from api.models import (
    Usuario, Funcionario, Veiculo, Vaga,
    Credencial, Reserva, FilaDeEspera,
    Incidente, Notificacao
)

class ModelConstraintsTest(TestCase):

    def setUp(self):
        # Criação de um usuário válido para uso nos testes
        self.usuario = Usuario.objects.create(
            cpf="12345678901",
            nome="João Teste",
            tipo="visitante",
            email="joao@example.com",
            senha="12345",
            prioridade=1,
            foto="https://example.com/foto.jpg"
        )

    def test_usuario_foto_invalida(self):
        # Testa validação de URL inválida na foto
        self.usuario.foto = "not-a-url"
        with self.assertRaises(ValidationError):
            self.usuario.full_clean()  # Valida os campos do modelo

    def test_usuario_prioridade_negativa(self):
        # Testa se valor negativo em prioridade levanta erro (restrição: >= 0)
        self.usuario.prioridade = -1
        with self.assertRaises(ValidationError):
            self.usuario.full_clean()

    def test_usuario_tipo_invalido(self):
        # Testa um valor inválido para o campo tipo (fora das opções do choices)
        self.usuario.tipo = "superadmin"
        with self.assertRaises(ValidationError):
            self.usuario.full_clean()

    def test_veiculo_url_invalida(self):
        # Testa URL inválida na imagem da placa
        veiculo = Veiculo(
            placa="ABC1234",
            modelo="Model X",
            marca="Tesla",
            tipo="eletrico",
            imagem_placa="invalid-url",
            usuario=self.usuario
        )
        with self.assertRaises(ValidationError):
            veiculo.full_clean()

    def test_veiculo_tipo_invalido(self):
        # Testa um tipo de veículo inválido
        veiculo = Veiculo(
            placa="XYZ9999",
            modelo="Corolla",
            marca="Toyota",
            tipo="voador",  # Valor fora do choices
            imagem_placa="https://placa.com/image.jpg",
            usuario=self.usuario
        )
        with self.assertRaises(ValidationError):
            veiculo.full_clean()

    def test_credencial_qrcode_url_invalida(self):
        # Testa URL inválida no campo qrcode da credencial
        credencial = Credencial(
            data_emissao=timezone.now(),
            data_expiracao=timezone.now() + timedelta(days=1),
            status="ativo",
            qrcode="bad-url"
        )
        with self.assertRaises(ValidationError):
            credencial.full_clean()

    def test_fila_de_espera_prioridade_negativa(self):
        # Testa valor negativo para prioridade na fila de espera
        with self.assertRaises(ValidationError):
            FilaDeEspera(
                prioridade=-5,
                data_hora=timezone.now(),
                status="aguardando",
                usuario=self.usuario
            ).full_clean()

    def test_incidente_gravidade_fora_intervalo(self):
        reserva = Reserva.objects.create(
            data_hora_entrada=timezone.now(),
            tipo="eventual",
            usuario=self.usuario
        )
        incidente = Incidente(
            gravidade=15,  # fora do intervalo
            acao="Avisar segurança",
            data_hora=timezone.now(),
            usuario=self.usuario,
            reserva=reserva
        )
        with self.assertRaises(ValidationError):
            incidente.full_clean()

    def test_reserva_on_delete_usuario_cascade(self):
        reserva = Reserva.objects.create(
            data_hora_entrada=timezone.now(),
            tipo="eventual",
            usuario=self.usuario
        )
        self.usuario.delete()
        with self.assertRaises(Reserva.DoesNotExist):
            Reserva.objects.get(pk=reserva.pk)

    def test_reserva_on_delete_veiculo_set_null(self):
        veiculo = Veiculo.objects.create(
            placa="AAA-0000",
            modelo="Civic",
            marca="Honda",
            tipo="convencional",
            usuario=self.usuario
        )
        reserva = Reserva.objects.create(
            data_hora_entrada=timezone.now(),
            tipo="eventual",
            usuario=self.usuario,
            veiculo=veiculo
        )
        veiculo.delete()
        reserva.refresh_from_db()
        self.assertIsNone(reserva.veiculo)


    def test_notificacao_tipo_invalido(self):
        # Testa tipo inválido de notificação
        notificacao = Notificacao(
            tipo="apagao",  # não faz parte do choices
            mensagem="Problema detectado",
            data_hora=timezone.now(),
            usuario=self.usuario
        )
        with self.assertRaises(ValidationError):
            notificacao.full_clean()

    
    

from django.urls import reverse
from rest_framework.test import APIClient

class LoginViewTest(TestCase):

    def setUp(self):
        self.client = APIClient()
        self.usuario = Usuario.objects.create(
            cpf="987.654.321-00",
            nome="Maria Eduarda",
            tipo="visitante",
            email="maria@gmail.com",
            senha="senha123",
        )

    def test_login_sucesso(self):
        url = reverse('login')  # ajuste o nome se for diferente
        response = self.client.post(url, {
            "email": "maria@gmail.com",
            "senha": "senha123"
        }, format='json')
        self.assertEqual(response.status_code, 200)
        self.assertIn("Usuário foi logado", response.data['detail'])

    def test_login_email_incorreto(self):
        url = reverse('login')
        response = self.client.post(url, {
            "email": "errado@example.com",
            "senha": "senha123"
        }, format='json')
        self.assertEqual(response.status_code, 400)
        self.assertIn("inválidos", response.data['detail'].lower())

    def test_login_senha_incorreta(self):
        url = reverse('login')
        response = self.client.post(url, {
            "email": "maria@gmail.com",
            "senha": "senha_errada"
        }, format='json')
        self.assertEqual(response.status_code, 400)
        self.assertIn("inválidos", response.data['detail'].lower())

    def test_login_campos_obrigatorios(self):
        url = reverse('login')
        response = self.client.post(url, {
            "email": "maria@gmail.com"
            # senha omitida
        }, format='json')
        self.assertEqual(response.status_code, 400)
        self.assertIn("obrigatórios", response.data['detail'].lower())

from django.urls import reverse
from rest_framework.test import APITestCase
from rest_framework import status
from api.models import Usuario, Veiculo

class VeiculoAPITest(APITestCase):
    def setUp(self):
        # Cria usuário com CPF como primary key
        self.usuario = Usuario.objects.create(
            cpf="111.222.333-44",
            nome="Carlos Oliveira",
            tipo="visitante",
            email="carlos@gmail.com",
            senha="password",
        )
        # Dados para POST na API (usuario como string/CPF)
        self.veiculo_data = {
            "placa": "DEF-1234",
            "modelo": "Sandero",
            "marca": "Renault",
            "tipo": "convencional",
            "imagem_placa": "https://img.com/placa.jpg",
            "usuario": self.usuario.cpf,
        }

    def test_create_veiculo(self):
        url = "/router/veiculos/"
        response = self.client.post(url, self.veiculo_data, format="json")
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(response.data["placa"], self.veiculo_data["placa"])
        self.assertEqual(response.data["usuario"], self.usuario.cpf)

    def test_list_veiculos(self):
        # Cria direto no banco (usa objeto)
        Veiculo.objects.create(
            placa="DEF1234",
            modelo="Sandero",
            marca="Renault",
            tipo="convencional",
            imagem_placa="https://img.com/placa.jpg",
            usuario=self.usuario,
        )
        url = "/router/veiculos/"
        response = self.client.get(url, format="json")
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertTrue(any(v["placa"] == "DEF1234" for v in response.data))

    def test_retrieve_veiculo(self):
        Veiculo.objects.create(
            placa="DEF1234",
            modelo="Sandero",
            marca="Renault",
            tipo="convencional",
            imagem_placa="https://img.com/placa.jpg",
            usuario=self.usuario,
        )
        url = "/router/veiculos/DEF1234/"
        response = self.client.get(url, format="json")
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data["placa"], "DEF1234")

    def test_update_veiculo(self):
        Veiculo.objects.create(
            placa="DEF1234",
            modelo="Sandero",
            marca="Renault",
            tipo="convencional",
            imagem_placa="https://img.com/placa.jpg",
            usuario=self.usuario,
        )
        url = "/router/veiculos/DEF1234/"
        novos_dados = self.veiculo_data.copy()
        novos_dados["modelo"] = "Sandero Stepway"
        response = self.client.put(url, novos_dados, format="json")
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data["modelo"], "Sandero Stepway")

    def test_partial_update_veiculo(self):
        Veiculo.objects.create(
            placa="DEF1234",
            modelo="Sandero",
            marca="Renault",
            tipo="convencional",
            imagem_placa="https://img.com/placa.jpg",
            usuario=self.usuario,
        )
        url = "/router/veiculos/DEF1234/"
        response = self.client.patch(url, {"marca": "RenaultX"}, format="json")
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data["marca"], "RenaultX")

    def test_delete_veiculo(self):
        Veiculo.objects.create(
            placa="DEF1234",
            modelo="Sandero",
            marca="Renault",
            tipo="convencional",
            imagem_placa="https://img.com/placa.jpg",
            usuario=self.usuario,
        )
        url = "/router/veiculos/DEF1234/"
        response = self.client.delete(url, format="json")
        self.assertEqual(response.status_code, status.HTTP_204_NO_CONTENT)
        self.assertFalse(Veiculo.objects.filter(placa="DEF1234").exists())
