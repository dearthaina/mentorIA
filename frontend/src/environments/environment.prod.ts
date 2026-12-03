// Configuração de PRODUÇÃO do frontend (usada por `ng build`).
// Substitui environment.ts no build via fileReplacements do angular.json.
//
// Só vai aqui a publishable key do Supabase (pública, vai para o navegador).
// NUNCA coloque a secret / service_role key no frontend.

export const environment = {
  supabaseUrl: 'https://jooszkvzdbnbgfthkuhx.supabase.co',
  supabaseAnonKey: 'sb_publishable_1ur6pIk-wmqKnrFUwcr0Kw_Rm_pv_rO',

  // TROQUE pelo endereço da API no Render (sem barra no final)
  apiUrl: 'https://mentoria-api.onrender.com',

  // Domínio aceito no login (o backend também valida)
  dominioInstitucional: 'eniac.edu.br',
};
