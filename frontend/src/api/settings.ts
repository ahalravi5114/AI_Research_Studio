import { apiClient } from '../services/apiClient';

export interface SupportedModel {
  id: string;
  name: string;
  provider: string;
  description: string;
  recommended: boolean;
}

export interface SettingsConfigResponse {
  active_model: string;
  temperature: number;
  max_tokens: number;
  provider: string;
  embedding_model: string;
  supported_models: SupportedModel[];
}

export const settingsApi = {
  async getConfig(): Promise<SettingsConfigResponse> {
    const response = await apiClient.get<SettingsConfigResponse>('/settings/config');
    return response.data;
  },

  async updateConfig(payload: { model_name: string; temperature: number; max_tokens: number }): Promise<any> {
    const response = await apiClient.post('/settings/config', payload);
    return response.data;
  },
};
