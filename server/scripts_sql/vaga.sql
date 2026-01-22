INSERT INTO api_vaga (tipo, localizacao) VALUES
-- Vagas Convencionais
('convencional', 'A1'),
('convencional', 'A2'),
-- ('convencional', 'A3'),
-- ('convencional', 'A4'),
-- ('convencional', 'A5'),
('convencional', 'B1'),
('convencional', 'B2'),
-- ('convencional', 'B3'),
-- ('convencional', 'B4'),
-- ('convencional', 'B5'),
('convencional', 'C1'),
('convencional', 'C2'),
-- ('convencional', 'C3'),
-- ('convencional', 'C4'),
-- ('convencional', 'C5'),

-- Vagas Elétricas
('eletrica', 'E1'),
('eletrica', 'E2'),
-- ('eletrica', 'E3'),
-- ('eletrica', 'E4'),
-- ('eletrica', 'E5'),

-- Vagas Preferenciais
('preferencial', 'P1'),
('preferencial', 'P2'),
('preferencial', 'P3'),
('preferencial', 'P4')
-- ('preferencial', 'P5')
ON CONFLICT (localizacao) DO NOTHING;

