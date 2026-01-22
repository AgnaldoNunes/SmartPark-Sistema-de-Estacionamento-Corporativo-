// CadastroUsuario.jsx
import React, { useState } from 'react';
import { criarUsuario } from '../../api';
import './CadastroUsuario.css';
import Button from '../Button/Button';
import TextInput from '../TextInput/TextInput';
import Select from '../Select/Select';

export default function CadastroUsuario({ onVoltar }) {
  const [usuario, setUsuario] = useState({
    cpf: '',
    nome: '',
    tipo: 'visitante',
    email: '',
    senha: '',
    prioridade: '',
    foto: ''
  });

  const [veiculo, setVeiculo] = useState({
    placa: '',
    modelo: '',
    marca: '',
    tipo: 'convencional',
    imagem_placa: ''
  });

  const [erro, setErro] = useState('');
  const [mensagem, setMensagem] = useState('');

  const formatarCPF = (cpf) => {
    cpf = cpf.replace(/\D/g, '');
    cpf = cpf.substring(0, 11);
    cpf = cpf.replace(/(\d{3})(\d)/, '$1.$2');
    cpf = cpf.replace(/(\d{3})(\d)/, '$1.$2');
    cpf = cpf.replace(/(\d{3})(\d{1,2})$/, '$1-$2');
    return cpf;
  };

  const handleChangeUsuario = (e) => {
    const { name, value } = e.target;
    if (name === 'cpf') {
      const cpfFormatado = formatarCPF(value);
      setUsuario({ ...usuario, cpf: cpfFormatado });
    } else {
      setUsuario({ ...usuario, [name]: value });
    }
  };

  const handleChangeVeiculo = (e) => {
    setVeiculo({ ...veiculo, [e.target.name]: e.target.value });
  };

  const handleSubmit = async (e) => {
    e.preventDefault();
    setErro('');
    setMensagem('');

    try {
      const dados = {
        ...usuario,
        veiculos: [veiculo],
      };
      await criarUsuario(dados);
      setMensagem('Usuário criado com sucesso!');
    } catch (err) {
      setErro(err.message || 'Erro ao criar usuário');
    }
  };

  return (
    <div className="cadastro-background">
      <div className="cadastro-overlay"></div>
      <div className="cadastro-container">
        <form className="cadastro-form" onSubmit={handleSubmit}>
          <div className="cadastro-header">
            <h2>Cadastro de usuário</h2>
            <p className="cadastro-subtitle">Preencha os dados abaixo</p>
          </div>

          <div className="form-section">
            <h3>Dados pessoais</h3>
            <div className="form-group">
              <TextInput
                name="cpf"
                value={usuario.cpf}
                onChange={handleChangeUsuario}
                required
                placeholder="CPF"
              />
            </div>
            <div className="form-group">
              <TextInput
                name="nome"
                value={usuario.nome}
                onChange={handleChangeUsuario}
                required
                placeholder="Nome completo"
              />
            </div>
            <div className="form-group">
              <TextInput
                name="email"
                value={usuario.email}
                onChange={handleChangeUsuario}
                required
                placeholder="E-mail"
                type="email"
              />
            </div>
            <div className="form-group">
              <TextInput
                type="password"
                name="senha"
                value={usuario.senha}
                onChange={handleChangeUsuario}
                required
                placeholder="Senha"
              />
            </div>
            <div className="form-group">
              <Select 
                name="tipo" 
                value={usuario.tipo} 
                onChange={handleChangeUsuario}
                className="form-select"
              >
                <option value="visitante">Visitante</option>
                <option value="funcionario">Funcionário</option>
                <option value="administrador">Administrador</option>
              </Select>
            </div>
            
            {usuario.tipo === 'funcionario' && (
              <>
                <div className="form-group">
                  <TextInput
                    name="hierarquia_do_cargo"
                    onChange={handleChangeUsuario}
                    placeholder="Cargo"
                  />
                </div>
                <div className="form-group">
                  <TextInput
                    name="departamento"
                    onChange={handleChangeUsuario}
                    placeholder="Departamento"
                  />
                </div>
              </>
            )}
            
            <div className="form-group">
              <TextInput
                name="prioridade"
                type="number"
                value={usuario.prioridade}
                onChange={handleChangeUsuario}
                placeholder="Prioridade"
              />
            </div>
            <div className="form-group">
              <TextInput
                name="foto"
                value={usuario.foto}
                onChange={handleChangeUsuario}
                placeholder="URL da foto (opcional)"
              />
            </div>
          </div>

          <div className="form-section">
            <h3>Dados do veículo</h3>
            <div className="form-group">
              <TextInput
                name="placa"
                value={veiculo.placa}
                onChange={handleChangeVeiculo}
                required
                placeholder="Placa"
              />
            </div>
            <div className="form-group">
              <TextInput
                name="modelo"
                value={veiculo.modelo}
                onChange={handleChangeVeiculo}
                required
                placeholder="Modelo"
              />
            </div>
            <div className="form-group">
              <TextInput
                name="marca"
                value={veiculo.marca}
                onChange={handleChangeVeiculo}
                required
                placeholder="Marca"
              />
            </div>
            <div className="form-group">
              <Select
                name="tipo"
                value={veiculo.tipo}
                onChange={handleChangeVeiculo}
                className="form-select"
              >
                <option value="convencional">Convencional</option>
                <option value="eletrico">Elétrico</option>
              </Select>
            </div>
            <div className="form-group">
              <TextInput
                name="imagem_placa"
                value={veiculo.imagem_placa}
                onChange={handleChangeVeiculo}
                placeholder="URL da imagem da placa (opcional)"
              />
            </div>
          </div>

          <div className="form-actions">
            <Button type="submit" className="primary-button">
              Cadastrar
            </Button>
            <Button type="button" onClick={onVoltar} className="secondary-button">
              Voltar ao Login
            </Button>
          </div>

          {mensagem && <div className="success-message">{mensagem}</div>}
          {erro && <div className="error-message">{erro}</div>}
        </form>
      </div>
    </div>
  );
}