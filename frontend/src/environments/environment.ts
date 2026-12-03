// Configuração do frontend do MentorIA.
//
// Preencha os dois campos do Supabase com os valores de:
//   Supabase > Project Settings > API
//   - Project URL
//   - anon / publishable key  (NUNCA use a service_role key aqui)
//
// A chave anon é pública por natureza: ela vai para o navegador.
// A segurança dos dados fica no backend, que valida o token de cada requisição.

export const environment = {
  supabaseUrl: 'https://jooszkvzdbnbgfthkuhx.supabase.co',
  supabaseAnonKey: 'sb_publishable_1ur6pIk-wmqKnrFUwcr0Kw_Rm_pv_rO',

  // Endereço da API FastAPI (uvicorn api.main:app --reload)
  apiUrl: 'http://localhost:8000',

  // Domínio aceito no login (o backend também valida)
  dominioInstitucional: 'eniac.edu.br',
};
