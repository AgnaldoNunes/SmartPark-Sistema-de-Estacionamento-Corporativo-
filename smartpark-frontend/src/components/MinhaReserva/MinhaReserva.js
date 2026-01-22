import React, { useEffect, useState } from 'react';
import { buscarReservaPorCpf, confirmarEntrada, confirmarSaida } from '../../api';
import Button from '../Button/Button'; 
import './MinhaReserva.css';
import FilaDeEspera from '../FilaDeEspera/FilaDeEspera';

export default function MinhaReserva({ cpf }) {
  const [reservas, setReservas] = useState([]);
  const [mensagem, setMensagem] = useState('');
  const [erro, setErro] = useState('');
  const [abaAtiva, setAbaAtiva] = useState('reservas'); 
  const [carregando, setCarregando] = useState(false);

  useEffect(() => {
    if (!cpf) return;

    async function carregarReservas() {
      setMensagem('');
      setErro('');
      setCarregando(true);
      setReservas([]);

      try {
        const dados = await buscarReservaPorCpf(cpf);
        const dadosOrdenados = dados.sort((a, b) => b.id - a.id);
        setReservas(dadosOrdenados);
        if (dados.length === 0) setMensagem('Nenhuma reserva encontrada');
        setAbaAtiva('reservas'); 
      } catch (e) {
        setErro(e.message || 'Erro ao buscar reservas');
      } finally {
        setCarregando(false);
      }
    }

    carregarReservas();
  }, [cpf]);

  const handleEntrada = async (reserva) => {
    setMensagem('');
    setErro('');
    try {
      const res = await confirmarEntrada(reserva.credencial.id, reserva.veiculo.placa);
      setMensagem(res.mensagem || 'Entrada confirmada');

      if (res.reserva) {
        setReservas(old =>
          old.map(r => (r.id === res.reserva.id ? res.reserva : r))
        );
      } else {
        setReservas(old =>
          old.map(r => (r.id === reserva.id ? { ...r, status: 'entrada confirmada' } : r))
        );
      }
    } catch (e) {
      setErro(e.message || 'Erro ao confirmar entrada');
    }
  };

  const handleSaida = async (reserva) => {
    setMensagem('');
    setErro('');
    try {
      const res = await confirmarSaida(reserva.credencial.id, reserva.veiculo.placa);
      setMensagem(res.mensagem || 'Saída confirmada');

      if (res.reserva) {
        setReservas(old =>
          old.map(r => (r.id === res.reserva.id ? res.reserva : r))
        );
      } else {
        setReservas(old =>
          old.map(r => (r.id === reserva.id ? { ...r, status: 'concluida' } : r))
        );
      }
    } catch {
      setErro('Erro ao confirmar saída');
    }
  };

  return (
    <div className="minha-reserva-container">
      <h2>Minhas reservas</h2>

      {erro && <p className="minha-reserva-erro">{erro}</p>}
      {mensagem && <p className="minha-reserva-mensagem">{mensagem}</p>}

      {carregando && <p>Carregando reservas...</p>}

      {!carregando && (
        <>
          <div className="abas-container" style={{ marginTop: 20 }}>
            <button
              className={abaAtiva === 'reservas' ? 'aba-ativa' : ''}
              onClick={() => setAbaAtiva('reservas')}
            >
              Reservas
            </button>
            <button
              className={abaAtiva === 'fila' ? 'aba-ativa' : ''}
              onClick={() => setAbaAtiva('fila')}
            >
              Fila de espera
            </button>
          </div>

          {abaAtiva === 'reservas' && reservas.length > 0 && (
            <div className="minha-reserva-lista">
              <h3>Reservas encontradas</h3>
              {reservas.map((reserva) => (
                <div key={reserva.id} className="minha-reserva-card">
                  <p><strong>ID:</strong> {reserva.id}</p>
                  <p><strong>Tipo da reserva:</strong> {reserva.tipo}</p>
                  <p><strong>Status:</strong> {reserva.status}</p>
                  <p><strong>Data:</strong> {reserva.data}</p>
                  <p><strong>Placa do veículo:</strong> {reserva.veiculo?.placa || 'N/A'}</p>
                  <p><strong>Vaga:</strong> {reserva.vaga ? `${reserva.vaga.tipo} - ${reserva.vaga.localizacao}` : 'N/A'}</p>
                  <p><strong>Credencial (QR Code):</strong> {reserva.credencial?.qrcode || 'N/A'}</p>
                  <p><strong>Status da credencial:</strong> {reserva.credencial?.status || 'N/A'}</p>
                  {reserva.status !== 'cancelada' && reserva.status !== 'concluida' && (
                    <>
                      {reserva.credencial?.status === 'ativo' ? (
                        <Button onClick={() => handleEntrada(reserva)}>Confirmar entrada</Button>
                      ) : (
                        <Button onClick={() => handleSaida(reserva)}>Confirmar saída</Button>
                      )}
                    </>
                  )}
                </div>
              ))}
              {reservas.length === 0 && !mensagem && <p>Nenhuma reserva encontrada.</p>}
            </div>
          )}

          {abaAtiva === 'fila' && <FilaDeEspera cpf={cpf} />}
        </>
      )}
    </div>
  );
}
