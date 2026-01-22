import React, { useEffect, useState } from 'react';
import './MapaEstacionamento.css';
import Button from '../Button/Button';
import { listarMapaPorDia } from '../../api';
import TextInput from '../TextInput/TextInput';

export default function MapaEstacionamento({ setTela, vagaSelecionada, setVagaSelecionada, dataReserva, setDataReserva }) {
    const [vagas, setVagas] = useState([]);
    const [erro, setErro] = useState('');

    function selecionarVaga(id) {
        setVagaSelecionada(id);
    }

    useEffect(() => {
        async function carregarVagas() {
            try {
                const vagasAPI = await listarMapaPorDia(dataReserva);
                setVagas(vagasAPI.map(v => ({
                    id: v.vaga_id,
                    status: v.status,
                    placa: v.placa,
                    cpf: v.cpf,
                    hora_entrada: v.hora_entrada,
                    tipo: v.tipo
                })));
            } catch (e) {
                setErro('Erro ao carregar vagas');
            }
        }
        carregarVagas();
    }, [dataReserva]);

    return (
        <div>
            <h2>Selecione uma vaga</h2>
            <TextInput type="date" value={dataReserva} onChange={e => setDataReserva(e.target.value)} />
            {erro && <div style={{ color: 'red', marginBottom: 8 }}>{erro}</div>}
            <div className="estacionamento-grid">
                {vagas.map((vaga) => (
                    <button
                        key={vaga.id}
                        className={`vaga ${vaga.status} ${vagaSelecionada === vaga.id ? 'selecionada' : ''}`}
                        disabled={vaga.status !== 'disponivel'}
                        onClick={() => selecionarVaga(vaga.id)}
                        title={`Placa: ${vaga.placa || '-'}\nUsuário: ${vaga.cpf || '-'}\nHora entrada: ${vaga.hora_entrada || '-'}`}
                    >
                        {vaga.id}
                    </button>
                ))}
            </div>
            {vagaSelecionada && (
                <div style={{ textAlign: 'center', marginTop: 16 }}>
                    <strong>Vaga selecionada:</strong> {vagaSelecionada}
                </div>
            )}
            <div className="legenda-vagas">
                <span><span className="cor-vaga disponivel"></span> Disponível</span>
                <span><span className="cor-vaga ocupada"></span> Ocupada</span>
                <span><span className="cor-vaga bloqueada"></span> Bloqueada</span>
            </div>

            <Button type="button" onClick={() => setTela('reserva')}>Salvar</Button>
        </div>
    );
}
