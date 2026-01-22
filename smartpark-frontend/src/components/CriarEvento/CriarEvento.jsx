import React, { useState } from 'react';
import TextInput from '../TextInput/TextInput';
import Button from '../Button/Button';
import './CriarEvento.css';
import { criarEvento } from '../../api';
import { FaTrash } from 'react-icons/fa';

export default function CriarEvento({ cpf }) {
  const [titulo, setTitulo] = useState('');
  const [dataHora, setDataHora] = useState('');
  const [participantes, setParticipantes] = useState([{ cpf: '' }]);
  const [mensagem, setMensagem] = useState('');
  const [erro, setErro] = useState('');

  const agora = new Date();
  const dataMinima = new Date(agora.getTime() - agora.getTimezoneOffset() * 60000)
    .toISOString()
    .slice(0, 16);
    
  const handleAdicionarParticipante = () => {
    setParticipantes([...participantes, { cpf: '' }]);
  };

  const handleChangeParticipante = (index, field, value) => {
    const novosParticipantes = [...participantes];
    novosParticipantes[index][field] = value;
    setParticipantes(novosParticipantes);
  };

  const handleRemoverParticipante = (index) => {
    if (participantes.length > 1) {
      const novosParticipantes = [...participantes];
      novosParticipantes.splice(index, 1);
      setParticipantes(novosParticipantes);
    }
  };

  const handleCriar = async () => {
    setMensagem('');
    setErro('');

    if (!titulo || !dataHora) {
      setErro('Preencha todos os campos obrigatórios.');
      return;
    }

    const dataSelecionada = new Date(dataHora);
    const agora = new Date();
    
    if (dataSelecionada < agora) {
      setErro('Não é possível criar eventos em datas/horários passados');
      return;
    }

    try {
      const evento = {
        titulo,
        responsavel_cpf: cpf,
        data_hora: new Date(dataHora).toISOString(),
        participantes,
      };
      
      const res = await criarEvento(evento);
      setMensagem(res.mensagem || 'Evento criado com sucesso!');
      setTitulo('');
      setDataHora('');
      setParticipantes([{ cpf: '' }]);
    } catch (e) {
      setErro(e.message || 'Erro ao criar evento');
    }
  };


  function formatarCPF(cpf) {
    cpf = cpf.replace(/\D/g, ''); 
    cpf = cpf.slice(0, 11); 
    return cpf
      .replace(/(\d{3})(\d)/, '$1.$2')
      .replace(/(\d{3})(\d)/, '$1.$2')
      .replace(/(\d{3})(\d{1,2})$/, '$1-$2');
  }
  
  return (
    <div className="criar-evento-container">
      <h2>Criar evento</h2>
      <label style={{ fontWeight: 500 }}>Título</label>
      <TextInput placeholder="Digite aqui o título do evento..." value={titulo} onChange={(e) => setTitulo(e.target.value)} />
      
      <label style={{ fontWeight: 500 }}>CPF do responsável</label>
      <input
        type="text"
        value={cpf}
        disabled
        style={{ marginTop: 4 }}
      />

      <label style={{ fontWeight: 500 }}>Data e hora</label>
      <TextInput 
        type="datetime-local" 
        min={dataMinima}
        value={dataHora} 
        onChange={(e) => setDataHora(e.target.value)} 
      />

      <label style={{ fontWeight: 500 }}>CPF dos participantes</label>
      {participantes.map((participante, index) => (
          <div key={index} className="participante-row">
            <TextInput
              placeholder="Digite o CPF do participante"
              value={participante.cpf}
              onChange={(e) => handleChangeParticipante(index, 'cpf', formatarCPF(e.target.value))}
            />
            {participantes.length > 1 && (
              <button
                type="button"
                className="btn-remover"
                onClick={() => handleRemoverParticipante(index)}
                title="Remover participante"
              >
                <FaTrash />
              </button>
            )}
          </div>
        ))}

      <div className="botoes-participantes">
        <Button onClick={handleAdicionarParticipante}>+ Adicionar participante</Button>
      </div>
      
      <Button onClick={handleCriar}>Criar evento</Button>

      {erro && <p className="criar-evento-erro">{erro}</p>}
      {mensagem && <p className="criar-evento-mensagem">{mensagem}</p>}
    </div>
  );
}
