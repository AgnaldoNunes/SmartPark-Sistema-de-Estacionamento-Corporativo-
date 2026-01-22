// src/App.js
import React, { useState, useEffect } from 'react';
import CriarReserva from './components/CriarReserva/CriarReserva';
import MinhaReserva from './components/MinhaReserva/MinhaReserva';
import Button from './components/Button/Button';
import CriarEvento from './components/CriarEvento/CriarEvento';
import Eventos from './components/Eventos/Eventos';
import Pagamentos from './components/Pagamentos/Pagamentos';
import MapaEstacionamento from './components/MapaEstacionamento/MapaEstacionamento';
import Login from './components/Login/Login';
import Notificacoes from './components/Notificacoes/Notificacoes';
import MeuPerfil from './components/MeuPerfil/MeuPerfil';
import AdicionarVeiculo from './components/AdicionarVeiculo/AdicionarVeiculo';
import './App.css';

export default function App() {
  const [tela, setTela] = useState('reserva');
  const [vagaSelecionada, setVagaSelecionada] = useState(null);
  const [idReserva, setIdReserva] = useState(null);
  const [autenticado, setAutenticado] = useState(false);
  const [cpfUsuario, setCpfUsuario] = useState(null);
  const [dataReserva, setDataReserva] = useState(new Date().toISOString().slice(0, 10));
  const [dadosReserva, setDadosReserva] = useState({
    cpf: '',
    data: '',
    tipo: 'recorrente',
    veiculo: ''
  });
  const [tipoUsuario, setTipoUsuario] = useState(null);

  useEffect(() => {
    async function carregarTipo() {
      try {
        const res = await fetch(`http://localhost:8000/api/perfil/${cpfUsuario}/`);
        const dados = await res.json();
        console.log("Resposta do perfil:", dados);

        const tipo = dados.usuario?.tipo;
        console.log("tipo:", tipo);
        setTipoUsuario(tipo);
      } catch (e) {
        console.error('Erro ao buscar tipo do usuário:', e);
      }
    }

    if (cpfUsuario) {
      carregarTipo();
    }
  }, [cpfUsuario]);

  if (!autenticado) {
    return (
      <Login onLogin={(cpf) => {
        setCpfUsuario(cpf);
        setAutenticado(true);
        setTela('perfil');
      }} />

    );
  }

  return (
    <div className="app-layout">
      <nav className="sidebar">
        <div className="logo-container">
          <img
            src="/imagens/logotipo.png"
            alt="SmartPark Logo"
            className="sidebar-logo"
          />
        </div>
        <Button onClick={() => setTela('perfil')}>Meu perfil</Button>
        <Button onClick={() => setTela('veiculo')}>Meus veículos</Button>
        <Button onClick={() => setTela('reserva')}>Criar reserva</Button>
        <Button onClick={() => setTela('minha')}>Minhas reservas</Button>
        <Button onClick={() => setTela('evento')}>Criar evento</Button>
        <Button onClick={() => setTela('eventos')}>Eventos</Button>
        <Button onClick={() => setTela('pagamentos')}>Pagamentos</Button>
        <Button onClick={() => setTela('notificacoes')}>Notificações</Button>

        <div className="logout-container">
          <Button
            onClick={() => {
              setAutenticado(false);
              setCpfUsuario(null);
            }}
            className="logout-button"
          >
            Sair
          </Button>

        </div>
      </nav>


      <main className="conteudo">

        {tela === 'minha' && <MinhaReserva idReserva={idReserva} cpf={cpfUsuario} />}
        {tela === 'evento' && <CriarEvento cpf={cpfUsuario} />}
        {tela === 'eventos' && <Eventos cpf={cpfUsuario} tipo={tipoUsuario} />}
        {tela === 'pagamentos' && <Pagamentos cpf={cpfUsuario} />}

        {tela === 'reserva' && (
          <CriarReserva
            setTela={setTela}
            setIdReserva={setIdReserva}
            vagaSelecionada={vagaSelecionada}
            setVagaSelecionada={setVagaSelecionada}
            setDadosReserva={setDadosReserva}
            dadosReserva={dadosReserva}
            cpf={cpfUsuario}
            dataReserva={dataReserva}
            setDataReserva={setDataReserva}
          />
        )}

        {tela === 'mapa' && (
          <MapaEstacionamento
            setTela={setTela}
            vagaSelecionada={vagaSelecionada}
            setVagaSelecionada={setVagaSelecionada}
            dataReserva={dataReserva}
            setDataReserva={setDataReserva}
          />
        )}

        {tela === 'notificacoes' && <Notificacoes cpf={cpfUsuario} />}
        {tela === 'perfil' && <MeuPerfil cpf={cpfUsuario} />}
        {tela === 'veiculo' && <AdicionarVeiculo cpfUsuario={cpfUsuario} />}

      </main>
    </div>
  );
}
