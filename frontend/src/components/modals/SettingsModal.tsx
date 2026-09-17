import React, { useEffect, useState } from 'react';
import { motion, AnimatePresence } from 'framer-motion';
import { FiX, FiCheck, FiSliders, FiCpu, FiZap, FiServer } from 'react-icons/fi';
import { settingsApi, type SupportedModel, type SettingsConfigResponse } from '../../api/settings';


interface SettingsModalProps {
  isOpen: boolean;
  onClose: () => void;
}

export const SettingsModal: React.FC<SettingsModalProps> = ({ isOpen, onClose }) => {
  const [config, setConfig] = useState<SettingsConfigResponse | null>(null);
  const [selectedModel, setSelectedModel] = useState<string>('');
  const [temperature, setTemperature] = useState<number>(0.2);
  const [maxTokens, setMaxTokens] = useState<number>(1024);
  const [saving, setSaving] = useState<boolean>(false);
  const [savedSuccess, setSavedSuccess] = useState<boolean>(false);

  useEffect(() => {
    if (isOpen) {
      settingsApi.getConfig().then((res) => {
        setConfig(res);
        setSelectedModel(res.active_model);
        setTemperature(res.temperature);
        setMaxTokens(res.max_tokens);
      }).catch(console.error);
    }
  }, [isOpen]);

  const handleSave = async () => {
    setSaving(true);
    setSavedSuccess(false);
    try {
      await settingsApi.updateConfig({
        model_name: selectedModel,
        temperature,
        max_tokens: maxTokens,
      });
      setSavedSuccess(true);
      setTimeout(() => setSavedSuccess(false), 2500);
    } catch (err) {
      console.error('Failed to save settings:', err);
    } finally {
      setSaving(false);
    }
  };

  if (!isOpen) return null;

  return (
    <AnimatePresence>
      <div className="fixed inset-0 z-50 flex items-center justify-center p-4 bg-black/60 backdrop-blur-sm">
        <motion.div
          initial={{ opacity: 0, scale: 0.95 }}
          animate={{ opacity: 1, scale: 1 }}
          exit={{ opacity: 0, scale: 0.95 }}
          className="w-full max-w-2xl bg-card border border-border-primary rounded-2xl shadow-2xl overflow-hidden flex flex-col max-h-[90vh]"
        >
          {/* Modal Header */}
          <div className="px-6 py-4 border-b border-border-primary flex items-center justify-between bg-background/50">
            <div className="flex items-center gap-2 text-text-primary font-semibold text-lg">
              <FiSliders className="text-accent" size={20} />
              <span>System Settings & Model Configuration</span>
            </div>
            <button
              onClick={onClose}
              className="p-2 text-text-muted hover:text-text-primary rounded-lg hover:bg-card/80 transition-colors"
            >
              <FiX size={20} />
            </button>
          </div>

          {/* Modal Body */}
          <div className="p-6 overflow-y-auto space-y-6 flex-1">
            {/* LLM Model Selection */}
            <div>
              <label className="text-sm font-semibold text-text-primary flex items-center gap-2 mb-3">
                <FiCpu className="text-accent" /> Active LLM Model Provider
              </label>
              <div className="grid grid-cols-1 md:grid-cols-2 gap-3">
                {config?.supported_models.map((model: SupportedModel) => {
                  const isSelected = selectedModel === model.id;
                  return (
                    <div
                      key={model.id}
                      onClick={() => setSelectedModel(model.id)}
                      className={`p-4 rounded-xl border cursor-pointer transition-all ${
                        isSelected
                          ? 'border-accent bg-accent/10 shadow-[0_0_15px_rgba(99,102,241,0.2)]'
                          : 'border-border-primary bg-card/40 hover:border-text-muted'
                      }`}
                    >
                      <div className="flex items-center justify-between mb-1">
                        <span className="font-semibold text-sm text-text-primary flex items-center gap-1.5">
                          {model.name}
                          {model.recommended && (
                            <span className="text-[10px] bg-accent/20 text-accent px-1.5 py-0.5 rounded font-bold">
                              FAST
                            </span>
                          )}
                        </span>
                        {isSelected && <FiCheck className="text-accent" size={16} />}
                      </div>
                      <p className="text-xs text-text-muted leading-relaxed">{model.description}</p>
                    </div>
                  );
                })}
              </div>
            </div>

            {/* Creativity / Temperature Control */}
            <div className="space-y-2">
              <div className="flex justify-between items-center">
                <label className="text-sm font-semibold text-text-primary flex items-center gap-2">
                  <FiZap className="text-accent" /> Temperature (Creativity): <span className="text-accent font-mono">{temperature}</span>
                </label>
                <span className="text-xs text-text-muted">
                  {temperature <= 0.2 ? 'Deterministic & Precise' : temperature <= 0.7 ? 'Balanced' : 'Creative & Diverse'}
                </span>
              </div>
              <input
                type="range"
                min="0.0"
                max="1.0"
                step="0.05"
                value={temperature}
                onChange={(e) => setTemperature(parseFloat(e.target.value))}
                className="w-full accent-accent cursor-pointer"
              />
            </div>

            {/* Max Output Tokens */}
            <div className="space-y-2">
              <div className="flex justify-between items-center">
                <label className="text-sm font-semibold text-text-primary flex items-center gap-2">
                  <FiServer className="text-accent" /> Max Output Token Limit: <span className="text-accent font-mono">{maxTokens}</span>
                </label>
              </div>
              <input
                type="range"
                min="256"
                max="4096"
                step="256"
                value={maxTokens}
                onChange={(e) => setMaxTokens(parseInt(e.target.value))}
                className="w-full accent-accent cursor-pointer"
              />
            </div>
          </div>

          {/* Modal Footer */}
          <div className="px-6 py-4 border-t border-border-primary bg-background/50 flex items-center justify-between">
            {savedSuccess ? (
              <span className="text-xs text-success flex items-center gap-1 font-medium">
                <FiCheck /> Settings saved successfully!
              </span>
            ) : (
              <span className="text-xs text-text-muted">Changes apply immediately to upcoming queries.</span>
            )}
            <div className="flex items-center gap-3">
              <button
                onClick={onClose}
                className="px-4 py-2 text-sm text-text-muted hover:text-text-primary rounded-lg transition-colors"
              >
                Cancel
              </button>
              <button
                onClick={handleSave}
                disabled={saving}
                className="px-5 py-2 text-sm font-medium bg-accent hover:bg-accent/90 text-white rounded-lg transition-colors shadow-lg shadow-accent/20"
              >
                {saving ? 'Saving...' : 'Save Preferences'}
              </button>
            </div>
          </div>
        </motion.div>
      </div>
    </AnimatePresence>
  );
};
