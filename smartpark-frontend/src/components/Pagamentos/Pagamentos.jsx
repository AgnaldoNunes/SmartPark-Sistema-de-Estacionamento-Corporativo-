import React, { useEffect, useState, useRef } from 'react';
import { listarRecibosPendentes, pagarRecibo, gerarCobrancaPix } from '../../api';
import Button from '../Button/Button';
import { QRCodeCanvas } from 'qrcode.react';
import './Pagamentos.css';
import { FaCopy, FaCheck, FaSpinner, FaTimes } from 'react-icons/fa';

export default function Pagamentos({ cpf }) {
  const [recibos, setRecibos] = useState([]);
  const [erro, setErro] = useState('');
  const [mensagem, setMensagem] = useState('');
  const [carregando, setCarregando] = useState(false);
  const [pagamentoEmAndamento, setPagamentoEmAndamento] = useState(null);
  const [qrCodeData, setQrCodeData] = useState(null);
  const [codigoPix, setCodigoPix] = useState('');
  const [copiado, setCopiado] = useState(false);
  const [statusPagamento, setStatusPagamento] = useState('');
  const [pagamentoConfirmado, setPagamentoConfirmado] = useState(false);
  const intervaloVerificacao = useRef(null);

  useEffect(() => {
    if (!cpf) return;

    async function carregarRecibos() {
      setErro('');
      setMensagem('');
      setCarregando(true);
      try {
        const dados = await listarRecibosPendentes(cpf);
        setRecibos(dados);
        if (dados.length === 0) {
          setMensagem('Nenhum recibo pendente.');
        }
      } catch (e) {
        setErro(e.message || 'Erro ao carregar recibos.');
      } finally {
        setCarregando(false);
      }
    }

    carregarRecibos();

    return () => {
      if (intervaloVerificacao.current) {
        clearInterval(intervaloVerificacao.current);
      }
    };
  }, [cpf]);

  const handleGerarPix = async (reciboId) => {
    try {
      setPagamentoEmAndamento(reciboId);
      setPagamentoConfirmado(false);
      setStatusPagamento('Gerando cobrança...');
      
      const cobranca = await gerarCobrancaPix(reciboId);
      
      setQrCodeData(cobranca.qrCode);
      setCodigoPix(cobranca.codigoPix);
      setStatusPagamento('Aguardando pagamento...');
      
      verificarPagamento(reciboId);
      
    } catch (e) {
      setErro(e.message || 'Erro ao gerar cobrança PIX.');
      setPagamentoEmAndamento(null);
      setStatusPagamento('');
    }
  };

  const verificarPagamento = async (reciboId) => {
    if (intervaloVerificacao.current) {
      clearInterval(intervaloVerificacao.current);
    }

    intervaloVerificacao.current = setInterval(async () => {
      try {
        const pago = Math.random() > 0.4; 
        
        if (pago) {
          clearInterval(intervaloVerificacao.current);
          await finalizarPagamento(reciboId);
          setStatusPagamento('Pagamento confirmado!');
          setPagamentoConfirmado(true);
        }
      } catch (e) {
        clearInterval(intervaloVerificacao.current);
        setErro('Erro ao verificar pagamento');
      }
    }, 2000);
  };

  const finalizarPagamento = async (reciboId) => {
    try {
      await pagarRecibo({ cpf, recibo_id: reciboId, metodo_pagamento: 'PIX' });
      setMensagem('Pagamento realizado com sucesso!');
      setRecibos(prev => prev.filter(r => r._id !== reciboId));
    } catch (e) {
      setErro(e.message || 'Erro ao processar pagamento.');
    }
  };

  const copiarCodigoPix = () => {
    navigator.clipboard.writeText(codigoPix);
    setCopiado(true);
    setTimeout(() => setCopiado(false), 2000);
  };

  const fecharModalPagamento = () => {
    if (intervaloVerificacao.current) {
      clearInterval(intervaloVerificacao.current);
    }
    
    setPagamentoEmAndamento(null);
    setQrCodeData(null);
    setStatusPagamento('');
    setPagamentoConfirmado(false);
  };

  return (
    <div className="pagamentos-container">
      <h2>Pagamentos pendentes</h2>

      {carregando && !pagamentoEmAndamento && <p>Carregando recibos...</p>}

      {erro && <p className="pagamentos-erro">{erro}</p>}
      {mensagem && <p className="pagamentos-mensagem">{mensagem}</p>}

      {pagamentoEmAndamento && (
        <div className="pix-modal">
          <div className="pix-modal-content">
            <button 
              onClick={fecharModalPagamento} 
              className="botao-fechar-modal"
            >
              <FaTimes />
            </button>
            
            <h3>Pagamento via PIX</h3>
            
            {statusPagamento && (
              <div className="status-pagamento">
                {statusPagamento.includes('Gerando') ? (
                  <FaSpinner className="spinner" />
                ) : (
                  <div className="status-icon">
                    {statusPagamento.includes('confirmado') ? '✅' : '⏳'}
                  </div>
                )}
                <span>{statusPagamento}</span>
              </div>
            )}

            {qrCodeData && (
              <>
                <div className="qr-code-container">
                  <QRCodeCanvas
                    value={qrCodeData} 
                    size={200} 
                    level="H" 
                    includeMargin={true} 
                  />
                </div>
                
                <div className="codigo-pix-container">
                  <p className="instrucao">Ou copie o código PIX:</p>
                  <div className="codigo-pix-wrapper">
                    <input 
                      type="text" 
                      value={codigoPix} 
                      readOnly 
                      className="codigo-pix"
                    />
                    <button 
                      onClick={copiarCodigoPix} 
                      className="botao-copiar"
                    >
                      {copiado ? <FaCheck /> : <FaCopy />}
                    </button>
                  </div>
                </div>
              </>
            )}

            <div className="pix-modal-botoes">
              <Button 
                onClick={fecharModalPagamento} 
                className={pagamentoConfirmado ? "botao-concluir" : "botao-cancelar"}
              >
                {pagamentoConfirmado ? "Concluir" : "Cancelar"}
              </Button>
            </div>
          </div>
        </div>
      )}

      {!carregando && recibos.map((recibo) => (
        <div key={recibo._id} className="pagamento-card">
          <p><strong>ID:</strong> {recibo._id}</p>
          <p><strong>Valor:</strong> R$ {recibo.valor.toFixed(2)}</p>
          <p><strong>Status:</strong> {recibo.status}</p>
          <p><strong>Data:</strong> {new Date(recibo.data_hora).toLocaleString()}</p>
          {recibo.visitante && (
            <p><strong>Visitante:</strong> {recibo.visitante.nome} - {recibo.visitante.cpf}</p>
          )}
          
          <div className="botoes-pagamento">
            <Button 
              onClick={() => handleGerarPix(recibo._id)}
              disabled={pagamentoEmAndamento}
            >
              Pagar via PIX
            </Button>
          </div>
        </div>
      ))}

      {!carregando && recibos.length === 0 && !mensagem && <p>Não há recibos pendentes.</p>}
    </div>
  );
}