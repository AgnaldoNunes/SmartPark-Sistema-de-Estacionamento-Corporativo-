import React, { useEffect, useState } from 'react';
import { buscarPerfil, atualizarFotoUsuario } from '../../api';
import './MeuPerfil.css';
import { FaPen, FaTimes, FaCheck } from 'react-icons/fa';

export default function MeuPerfil({ cpf }) {
  const [usuario, setUsuario] = useState(null);
  const [veiculos, setVeiculos] = useState([]);
  const [erro, setErro] = useState('');
  const [editandoFoto, setEditandoFoto] = useState(false);
  const [novaUrl, setNovaUrl] = useState('');

  useEffect(() => {
    async function carregarPerfil() {
      try {
        const dados = await buscarPerfil(cpf);
        setUsuario(dados.usuario);
        setVeiculos(dados.veiculos || []);
        setErro('');
      } catch (e) {
        setErro('Erro ao carregar perfil');
      }
    }
    carregarPerfil();
  }, [cpf]);

  const handleAtualizarFoto = async () => {
    if (!novaUrl) return;

    try {
      const res = await atualizarFotoUsuario(cpf, novaUrl);
      setUsuario(prev => ({ ...prev, foto: res.url }));
      setNovaUrl('');
      setEditandoFoto(false);
    } catch (e) {
      alert('Erro ao atualizar a foto');
    }
  };

  if (erro) return <div className="perfil-erro">{erro}</div>;
  if (!usuario) return <div className="perfil-erro">Carregando...</div>;

  return (
    <div className="meu-perfil-container">
      <h2 className="meu-perfil-titulo">Meu perfil</h2>

      <div className="perfil-sessao usuario-info">
        <div className="foto-container">
          <div className="foto-wrapper">
            <img
              src={usuario.foto || '/imagens/foto-padrao.png'}
              alt="Foto do usuário"
              className="perfil-foto"
            />
            <button 
              className="editar-foto-btn"
              onClick={() => setEditandoFoto(true)}
            >
              <FaPen size={14} />
            </button>
          </div>
        </div>

        {editandoFoto && (
          <div className="modal-editar-foto">
            <div className="modal-conteudo">
              <button 
                className="fechar-modal"
                onClick={() => {
                  setEditandoFoto(false);
                  setNovaUrl('');
                }}
              >
                <FaTimes />
              </button>
              
              <h3>Atualizar Foto</h3>
              <p>Insira a URL da nova imagem</p>
              
              <input
                type="text"
                placeholder="Cole a URL da nova foto"
                value={novaUrl}
                onChange={(e) => setNovaUrl(e.target.value)}
                className="url-input"
              />
              
              <div className="modal-botoes">
                <button
                  onClick={() => {
                    setEditandoFoto(false);
                    setNovaUrl('');
                  }}
                  className="btn-cancelar"
                >
                  Cancelar
                </button>
                <button
                  onClick={handleAtualizarFoto}
                  className="btn-confirmar"
                  disabled={!novaUrl}
                >
                  <FaCheck /> Confirmar
                </button>
              </div>
            </div>
          </div>
        )}

        <p className="perfil-dado"><strong>Nome:</strong> {usuario.nome}</p>
        <p className="perfil-dado"><strong>CPF:</strong> {usuario.cpf}</p>
        <p className="perfil-dado"><strong>Email:</strong> {usuario.email}</p>
        <p className="perfil-dado"><strong>Tipo:</strong> {usuario.tipo}</p>
        {usuario.prioridade !== null && (
          <p className="perfil-dado"><strong>Prioridade:</strong> {usuario.prioridade}</p>
        )}
        {usuario.hierarquia_do_cargo && (
          <p className="perfil-dado"><strong>Cargo:</strong> {usuario.hierarquia_do_cargo}</p>
        )}
        {usuario.departamento && (
          <p className="perfil-dado"><strong>Departamento:</strong> {usuario.departamento}</p>
        )}
      </div>

      <div className="perfil-sessao">
        <h3>Veículos cadastrados</h3>
        {veiculos.length === 0 && <p className="perfil-dado">Sem veículos cadastrados.</p>}
        {veiculos.map((v) => (
          <div key={v.placa} className="veiculo-card">
            {v.imagem_placa && (
              <img
                src={v.imagem_placa}
                alt={`Placa do veículo ${v.placa}`}
                className="imagem-placa"
              />
            )}
            <p><strong>Placa:</strong> {v.placa}</p>
            <p><strong>Modelo:</strong> {v.modelo}</p>
            <p><strong>Marca:</strong> {v.marca}</p>
            <p><strong>Tipo:</strong> {v.tipo}</p>
          </div>
        ))}
      </div>
    </div>
  );
}