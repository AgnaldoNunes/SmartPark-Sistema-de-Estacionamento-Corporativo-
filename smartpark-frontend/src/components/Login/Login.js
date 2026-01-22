// Login.js
import React, { useState } from 'react';
import Button from '../Button/Button';
import { login } from '../../api';
import CadastroUsuario from '../CadastroUsuario/CadastroUsuario';
import './Login.css';

export default function Login({ onLogin }) {
  const [usuario, setUsuario] = useState('');
  const [senha, setSenha] = useState('');
  const [erro, setErro] = useState('');
  const [mostrarCadastro, setMostrarCadastro] = useState(false);

  const API = 'http://localhost:8000/api'; 

  async function handleSubmit(e) {
    e.preventDefault();
    setErro('');
    try {
      await login(usuario, senha);
      const res = await fetch(`${API}/usuario/cpf/?email=${usuario}`);
      if (!res.ok) throw new Error('Erro ao obter CPF');
      const data = await res.json();
      const cpf = data.cpf;
      onLogin(cpf);
    } catch (err) {
      setErro(err.message);
    }
  }

  if (mostrarCadastro) {
    return <CadastroUsuario onVoltar={() => setMostrarCadastro(false)} />;
  }

  return (
    <div className="login-background">
      <div className="login-overlay"></div>
      <div className="login-container">
        <form onSubmit={handleSubmit} className="login-form">
          <div className="login-header">
            <h2>SmartPark</h2>
            <p className="login-subtitle">Gestão de Estacionamento Corporativo</p>
          </div>

          <div className="form-group">
            <input
              type="text"
              value={usuario}
              onChange={e => setUsuario(e.target.value)}
              required
              className="login-input"
              placeholder="E-mail"
            />
          </div>

          <div className="form-group">
            <input
              type="password"
              value={senha}
              onChange={e => setSenha(e.target.value)}
              required
              className="login-input"
              placeholder="Senha"
            />
          </div>

          <Button type="submit" className="login-button">Entrar</Button>

          {erro && <div className="login-erro">{erro}</div>}

          <div className="login-footer">
            <p>Não possui acesso?{' '}
              <button 
                type="button" 
                onClick={() => setMostrarCadastro(true)} 
                className="cadastro-link-botao"
              >
                Solicitar cadastro
              </button>
            </p>
          </div>
        </form>
      </div>
    </div>
  );
}