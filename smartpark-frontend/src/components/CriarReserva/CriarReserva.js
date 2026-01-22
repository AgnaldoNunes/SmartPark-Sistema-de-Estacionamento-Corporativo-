import React, { useEffect, useState } from 'react';
import { criarReserva, listarVeiculos } from '../../api';
import './CriarReserva.css';
import Button from '../Button/Button';
import TextInput from '../TextInput/TextInput';
import Select from '../Select/Select';

export default function CriarReserva({
  setTela,
  setIdReserva,
  setVagaSelecionada,
  vagaSelecionada,
  setDadosReserva,
  dadosReserva,
  cpf,
  dataReserva, 
  setDataReserva
}) {
  const [data, setData] = useState('');
  const [tipo, setTipo] = useState('recorrente');
  const [mensagem, setMensagem] = useState(null);
  const [erro, setErro] = useState(null);
  const [veiculos, setVeiculos] = useState([]);

  useEffect(() => {
    async function fetchVeiculos() {
      try {
        const lista = await listarVeiculos();
        const doUsuario = lista.filter(v => v.usuario === cpf);
        setVeiculos(doUsuario);

        if (doUsuario.length > 0) {
          setDadosReserva(prev => ({
            ...prev,
            veiculo: doUsuario.some(v => v.placa === prev.veiculo)
              ? prev.veiculo
              : doUsuario[0].placa
          }));
        } else {
          setDadosReserva(prev => ({
            ...prev,
            veiculo: ''
          }));
        }
      } catch (e) {
        setErro('Erro ao buscar veículos');
      }
    }
    if (cpf) fetchVeiculos();
  }, [cpf, setDadosReserva]);


  const handleDataChange = (e) => {
    setDadosReserva(prev => ({ ...prev, data: e.target.value }));
  };

  const handleTipoChange = (e) => {
    setDadosReserva(prev => ({ ...prev, tipo: e.target.value }));
  };

  const handleSubmit = async (e) => {
    e.preventDefault();
    setMensagem(null);
    setErro(null);

    if (!vagaSelecionada) {
      setErro('Selecione uma vaga!');
      return;
    }

    const dados = {
      data: dataReserva, 
      tipo: dadosReserva.tipo,
      cpf: cpf,
      veiculo: dadosReserva.veiculo,
      vaga: vagaSelecionada,
      status: 'ativa'
    };

    console.log('Enviando para backend:', dados);

    try {
      const resultado = await criarReserva(dados);
      setMensagem(resultado.mensagem || 'Reserva criada com sucesso!');
      setIdReserva && setIdReserva(resultado.id_reserva);
      setVagaSelecionada(null);
    } catch (err) {
      setErro(err.message || 'Erro ao criar reserva');
    }
  };

  const hoje = new Date().toLocaleDateString('sv-SE'); 

  return (
    <div className="criar-reserva-container">
      <h2>Criar reserva</h2>
      <form className="criar-reserva-form" onSubmit={handleSubmit}>
        <div>
          <label>Data </label>
          <TextInput
            type="date"
            value={dataReserva}
            onChange={e => setDataReserva(e.target.value)}
            min={hoje}
            required
          />
        </div>
        <div>
          <label>Tipo da reserva </label>
          <Select value={dadosReserva.tipo} onChange={handleTipoChange}>
            <option value="eventual">Eventual</option>
            <option value="recorrente">Recorrente</option>
          </Select>
        </div>
        <div>
          <label>Veículo </label>
          <Select
            value={dadosReserva.veiculo}
            onChange={e =>
              setDadosReserva(prev => ({
                ...prev,
                veiculo: e.target.value
              }))
            }
            required
          >
            <option value="" disabled>Selecione um veículo</option>
            {veiculos.map(v => (
              <option key={v.placa} value={v.placa}>
                {v.placa} - {v.marca} {v.modelo}
              </option>
            ))}
          </Select>

        </div>
        <div>
          <label>Selecione a vaga: </label>
          <Button
            type="button"
            className="botao-abrir-mapa"
            onClick={() => setTela('mapa')}
          >
            {vagaSelecionada ? `Vaga ${vagaSelecionada} (Alterar)` : 'Abrir Mapa'}
          </Button>

        </div>
        {vagaSelecionada && (
          <div className="vaga-escolhida">
            Vaga escolhida: <span>{vagaSelecionada}</span>
          </div>
        )}
        <Button type="submit">Criar Reserva</Button>
      </form>
      {mensagem && <p className="criar-reserva-mensagem">{mensagem}</p>}
      {erro && <p className="criar-reserva-erro">{erro}</p>}
    </div>
  );
}
