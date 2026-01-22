import React, { useState, useEffect } from 'react';
import './AdicionarVeiculo.css';
import Button from '../Button/Button';
import TextInput from '../TextInput/TextInput';
import {
    listarVeiculos,
    criarVeiculo,
    atualizarVeiculo,
    removerVeiculo
} from '../../api';

export default function AdicionarVeiculo({ cpfUsuario }) {
    const [veiculos, setVeiculos] = useState([]);
    const [form, setForm] = useState({
        placa: '',
        modelo: '',
        marca: '',
        tipo: 'convencional',
        imagem_placa: '',
    });
    const [editandoPlaca, setEditandoPlaca] = useState(null);
    const [erro, setErro] = useState('');

    // Buscar todos veículos do usuário logado
    useEffect(() => {
        async function fetchVeiculos() {
            try {
                const todos = await listarVeiculos();
                // Filtrar apenas do usuário logado
                const veiculosUsuario = todos.filter(v => v.usuario === cpfUsuario);
                setVeiculos(veiculosUsuario);
            } catch (e) {
                setErro(e.message);
            }
        }
        fetchVeiculos();
    }, [cpfUsuario]);

    // Atualiza form
    function handleChange(e) {
        setForm({ ...form, [e.target.name]: e.target.value });
    }

    // Cadastrar ou editar veículo
    async function handleSubmit(e) {
        e.preventDefault();
        try {
            setErro('');
            if (editandoPlaca) {
                await atualizarVeiculo(editandoPlaca, { ...form, usuario: cpfUsuario });
                setEditandoPlaca(null);
            } else {
                await criarVeiculo({ ...form, usuario: cpfUsuario });
            }
            // Atualiza lista
            const todos = await listarVeiculos();
            setVeiculos(todos.filter(v => v.usuario === cpfUsuario));
            setForm({ placa: '', modelo: '', marca: '', tipo: 'convencional', imagem_placa: '' });
        } catch (err) {
            setErro(err.message);
        }
    }

    // Editar
    function handleEditar(v) {
        setForm({
            placa: v.placa,
            modelo: v.modelo,
            marca: v.marca,
            tipo: v.tipo,
            imagem_placa: v.imagem_placa || '',
        });
        setEditandoPlaca(v.placa);
    }

    // Remover
    async function handleRemover(placa) {
        if (!window.confirm('Deseja remover este veículo?')) return;
        try {
            await removerVeiculo(placa);
            setVeiculos(veiculos.filter(v => v.placa !== placa));
            setForm({ placa: '', modelo: '', marca: '', tipo: 'convencional', imagem_placa: '' });
            setEditandoPlaca(null);
        } catch (err) {
            setErro(err.message);
        }
    }

    return (
        <div className="adicionar-veiculo">
            <h2 className="meus-veiculos-titulo">Meus veículos</h2>
            <h3>{editandoPlaca ? 'Editar veículo' : 'Adicionar veículo'}</h3>
            {erro && <div className="erro">{erro}</div>}
            <form onSubmit={handleSubmit}>
                <label>Placa </label>
                <TextInput
                    name="placa"
                    placeholder="Placa"
                    value={form.placa}
                    onChange={handleChange}
                    required
                    disabled={!!editandoPlaca}
                />
                <label>Modelo </label>
                <TextInput
                    name="modelo"
                    placeholder="Modelo"
                    value={form.modelo}
                    onChange={handleChange}
                    required
                />
                <label>Marca </label>
                <TextInput
                    name="marca"
                    placeholder="Marca"
                    value={form.marca}
                    onChange={handleChange}
                    required
                />
                <label>Tipo </label>
                <select name="tipo" value={form.tipo} onChange={handleChange}>
                    <option value="convencional">Convencional</option>
                    <option value="eletrico">Elétrico</option>
                </select>
                <label>Imagem </label>
                <TextInput
                    name="imagem_placa"
                    placeholder="URL da imagem (opcional)"
                    value={form.imagem_placa}
                    onChange={handleChange}
                />
                <Button 
                type="submit"
                style={{ marginTop: '15px' }} 
                >
                {editandoPlaca ? 'Salvar alterações' : 'Adicionar'}
                </Button>
                {editandoPlaca && (
                    <Button type="button" style={{ marginTop: '15px' }}  onClick={() => {
                        setEditandoPlaca(null);
                        setForm({ placa: '', modelo: '', marca: '', tipo: 'convencional', imagem_placa: '' });
                    }}>
                        Cancelar
                    </Button>
                )}
            </form>
            <h3>Veículos cadastrados</h3>
            <table>
                <thead>
                    <tr>
                        <th>Placa</th>
                        <th>Modelo</th>
                        <th>Marca</th>
                        <th>Tipo</th>
                        <th>Imagem</th>
                        <th>Ações</th>
                    </tr>
                </thead>
                <tbody>
                    {veiculos.map(v => (
                        <tr key={v.placa}>
                            <td>{v.placa}</td>
                            <td>{v.modelo}</td>
                            <td>{v.marca}</td>
                            <td>{v.tipo}</td>
                            <td>
                                {v.imagem_placa &&
                                    <img src={v.imagem_placa} alt="placa" style={{ width: 80 }} />
                                }
                            </td>
                            <td>
                                <div className="botoes-veiculo">
                                    <Button onClick={() => handleEditar(v)}>Editar</Button>
                                    <Button onClick={() => handleRemover(v.placa)}>Remover</Button>
                                </div>
                            </td>

                        </tr>
                    ))}
                </tbody>
            </table>
        </div>
    );
}
