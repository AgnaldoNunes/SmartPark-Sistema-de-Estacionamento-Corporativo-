import React, { useEffect, useState } from 'react';
import './Notificacoes.css';
import { buscarNotificacoes } from '../../api';
import { format } from 'date-fns';
import { ptBR } from 'date-fns/locale';

export default function Notificacoes({ cpf }) {  
  const [notificacoes, setNotificacoes] = useState([]);
  const [erro, setErro] = useState('');

  useEffect(() => {
    if (!cpf) return;
    carregarNotificacoes();
  }, [cpf]);

  async function carregarNotificacoes() {
    try {
      const dados = await buscarNotificacoes(cpf);
      setNotificacoes(dados);
      setErro('');
    } catch (e) {
      setErro(e.message || 'Erro ao carregar notificações.');
    }
  }

  function obterTitulo(tipo) {
    switch (tipo) {
      case 'reserva':
        return 'Atualização de reserva';
      case 'fila_de_espera':
        return 'Fila de espera';
      case 'incidente':
        return 'Incidente no Estacionamento';
      default:
        return 'Notificação';
    }
  }

  return (
    <div className="notificacoes-container">
      <h2>Notificações</h2>
      {erro && <p className="notificacoes-erro">{erro}</p>}
      {notificacoes.length === 0 && !erro && <p>Nenhuma notificação no momento.</p>}

      <ul className="notificacoes-lista">
        {notificacoes.map((notificacao) => (
          <li key={notificacao.id} className="notificacao-item">
            <div className="notificacao-cabecalho">
              <span className="notificacao-titulo">{obterTitulo(notificacao.tipo)}</span>
              <span className="notificacao-data">
                {format(new Date(notificacao.data_hora), "dd 'de' MMMM 'às' HH:mm", { locale: ptBR })}
              </span>
            </div>
            <p className="notificacao-mensagem">{notificacao.mensagem}</p>
          </li>
        ))}
      </ul>
    </div>
  );
}
