INSERT INTO api_veiculo (placa, modelo, marca, tipo, imagem_placa, usuario_id) VALUES
('ABC1D23', 'Corvette Z07', 'Chevrolet', 'convencional', 'https://quatrorodas.abril.com.br/wp-content/uploads/2021/09/corvette-2023.jpg?quality=70&strip=info&w=720&crop=1', '123.456.789-00'),
('XYZ4E56', 'Onix', 'Chevrolet', 'convencional', 'https://encrypted-tbn0.gstatic.com/images?q=tbn:ANd9GcRT5oFwuVUkn6EjvCFB2FnB8IqAbJ40_v4FxA&s', '987.654.321-00'),
('FGH7I89', 'Kwid', 'Renault', 'convencional', 'https://encrypted-tbn0.gstatic.com/images?q=tbn:ANd9GcTH0mH4sKej2zENF1tvUSZIV6KIXc9MuGfLjA&s', '111.222.333-44'),
('JKL0M12', 'HB20', 'Hyundai', 'convencional', 'https://www.leiloesmonteiro.com.br/arquivos/leiloes/lotes/imagens/064137f0436bf7.jpg', '222.333.444-55'),
('MNO3P45', 'Argo', 'Fiat', 'convencional', 'https://cdn.salaodocarro.com.br/_upload/carros/2024/02/29/fiat-argo-2020-cinza-339820-1.jpg', '333.444.555-66'),
('PQR6S78', 'T-Cross', 'Volkswagen', 'convencional', 'https://media.gazetadopovo.com.br/2019/03/236df397b9f0be929a7759f83d6349c2-gpMedium.jpg', '444.555.666-77'),
('STU9V01', 'Compass', 'Jeep', 'convencional', 'https://image1.mobiauto.com.br/images/api/images/v1.0/110888218/transform/fl_progressive,f_webp,q_70,w_592', '555.666.777-88'),
('VWX2Y34', 'Corolla', 'Toyota', 'convencional', 'https://www.leiloesmonteiro.com.br/arquivos/leiloes/lotes/imagens/062a510da5e296.jpg', '666.777.888-99'),
('YZA5B67', 'Civic', 'Honda', 'convencional', 'https://www.casadeleiloes.com.br/envios/leilao_lote_imagem58756.jpeg', '777.888.999-00'),
('BCD8C90', 'Tracker', 'Chevrolet', 'convencional', 'https://http2.mlstatic.com/D_NQ_NP_948381-MLU72751349877_112023-O.webp', '888.999.000-11')
ON CONFLICT (placa) DO NOTHING;