INSERT INTO api_usuario (cpf, nome, tipo, email, senha, prioridade, foto) VALUES
('123.456.789-00', 'Sabrina Araújo', 'administrador', 'sabrina@example.com', '12345', 1, 'https://encrypted-tbn0.gstatic.com/images?q=tbn:ANd9GcRmw11ZUpder3QMKuoQuAhuBza5C0_THz5WSA&s'),
('321.654.987-00', 'Samantha Miyahira', 'administrador', 'samantha@example.com', '12345', 1, NULL),
('987.654.321-00', 'Carlos Silva', 'funcionario', 'carlos@example.com', '12345', 2, 'https://images.generated.photos/tGHubInlYQSUapLmz6IdvNuew4iOgEMbgEtV0u_WB2s/rs:fit:256:256/czM6Ly9pY29uczgu/Z3Bob3Rvcy1wcm9k/LnBob3Rvcy92M18w/NTkzNTE4LmpwZw.jpg'),
('111.222.333-44', 'Ana Pereira', 'visitante', 'ana@example.com', '12345', NULL, 'https://images.generated.photos/th4K6xxxqT03w29lzk6V69H_MOWLfskeXd5LYwtfmHc/rs:fit:256:256/czM6Ly9pY29uczgu/Z3Bob3Rvcy1wcm9k/LnBob3Rvcy92M18w/MDkyMjc4LmpwZw.jpg'),
('222.333.444-55', 'Pedro Almeida', 'funcionario', 'pedro.a@example.com', '12345', 2, 'https://images.generated.photos/AFLkGiNyWSFzcNgoxC7-2zQx9SqgDgFux35beLCHRHo/rs:fit:256:256/czM6Ly9pY29uczgu/Z3Bob3Rvcy1wcm9k/LnBob3Rvcy92M18w/OTU3NDI1LmpwZw.jpg'),
('333.444.555-66', 'Mariana Costa', 'funcionario', 'mariana.c@example.com', '12345', 1, 'https://static.imasters.com.br/wp-content/uploads/2019/02/20110731/person04-300x300.jpg'),
('444.555.666-77', 'João Santos', 'visitante', 'joao.s@example.com', '12345', NULL, 'https://super.abril.com.br/wp-content/uploads/2019/02/tecnologia-ia-rostos-01.png?quality=70&w=720&crop=1'),
('555.666.777-88', 'Fernanda Lima', 'funcionario', 'fernanda.l@example.com', '12345', 3, 'https://kottke.org/cdn-cgi/image/format=auto,fit=scale-down,width=1200,metadata=none/plus/misc/images/ai-faces-01.jpg'),
('666.777.888-99', 'Ricardo Oliveira', 'funcionario', 'ricardo.o@example.com', '12345', 1, 'https://images.generated.photos/dxj-Y8hF-NwVRc0lyFSRwUxYlCeiBYc3KwgVszEn74k/rs:fit:256:256/czM6Ly9pY29uczgu/Z3Bob3Rvcy1wcm9k/LnBob3Rvcy92Ml8w/NTUxMTU1LmpwZw.jpg'),
('777.888.999-00', 'Amanda Souza', 'visitante', 'amanda.s@example.com', '12345', NULL, 'https://encrypted-tbn0.gstatic.com/images?q=tbn:ANd9GcRaooa_mRE9cli44DcupbeZQWbvgUIdY5ITsg&s'),
('888.999.000-11', 'Lucas Pereira', 'funcionario', 'lucas.p@example.com', '12345', 2, 'https://static01.nytimes.com/newsgraphics/2023-11-30-disinfo-ai-faces/28c36f34-35c8-4fa5-b12f-b4447c72fe6a/_assets/ai-2.jpg')
ON CONFLICT (cpf) DO NOTHING;