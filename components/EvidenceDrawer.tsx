import React from 'react';
import { A18SlideClaim } from '../evidence';
import { CopyButton } from './CopyButton';

interface EvidenceDrawerProps {
  isOpen: boolean;
  onClose: () => void;
  slideTitle: string;
  claims: A18SlideClaim[];
  manifestHash: string;
}

export const EvidenceDrawer: React.FC<EvidenceDrawerProps> = ({
  isOpen,
  onClose,
  slideTitle,
  claims,
  manifestHash
}) => {
  if (!isOpen) return null;

  const verificationActText = JSON.stringify(
    {
      protocol: 'A18.OS.PROVENANCE_ACT_v1',
      slideTitle,
      manifestHash,
      claimsCount: claims.length,
      claims: claims.map((c) => ({
        claimId: c.evidence.claimId,
        status: c.evidence.status,
        sha256: c.evidence.sha256 || null,
        text: c.text,
        riskNote: c.evidence.riskNote || null
      }))
    },
    null,
    2
  );

  return (
    <div
      className="absolute inset-0 z-50 bg-black/80 backdrop-blur-md flex flex-col justify-end transition-opacity p-4"
      onClick={onClose}
    >
      <div
        className="bg-zinc-900 border border-zinc-700/80 rounded-2xl p-5 max-h-[85%] overflow-y-auto space-y-4 text-left shadow-2xl"
        onClick={(e) => e.stopPropagation()}
      >
        <div className="flex items-center justify-between border-b border-zinc-800 pb-3">
          <div>
            <span className="text-[10px] font-mono uppercase tracking-widest text-amber-400 bg-amber-950/60 px-2 py-0.5 rounded border border-amber-800/60">
              A18.OS EVIDENCE INSPECTOR
            </span>
            <h3 className="text-base font-bold text-white mt-1 leading-snug">{slideTitle}</h3>
          </div>
          <button
            onClick={onClose}
            aria-label="Закрыть инспектор"
            className="text-zinc-400 hover:text-white p-1 text-sm font-mono cursor-pointer"
          >
            ✕
          </button>
        </div>

        <div className="space-y-3">
          <div className="text-[11px] font-mono text-zinc-400">
            <div className="flex items-center justify-between">
              <span>MANIFEST SHA-256:</span>
              <CopyButton text={verificationActText} label="Копировать акт" />
            </div>
            <div className="truncate text-zinc-300 font-mono select-all bg-black/50 p-1.5 rounded mt-1 border border-zinc-800">
              {manifestHash}
            </div>
          </div>

          <div className="space-y-2">
            <span className="text-[11px] font-mono uppercase text-zinc-400">Зарегистрированные клеймы:</span>
            {claims.map((c, i) => (
              <div key={i} className="bg-black/40 border border-zinc-800/80 rounded-xl p-3 space-y-1.5">
                <div className="flex items-center justify-between">
                  <span className="text-[10px] font-mono text-cyan-400">{c.evidence.claimId}</span>
                  <span className="text-[10px] font-mono px-2 py-0.5 rounded bg-amber-500/10 text-amber-300 border border-amber-500/20">
                    {c.evidence.status}
                  </span>
                </div>
                <p className="text-xs text-zinc-200 leading-relaxed">{c.text}</p>
                {c.evidence.sha256 && (
                  <div className="text-[10px] font-mono text-zinc-500 truncate">
                    SHA: {c.evidence.sha256}
                  </div>
                )}
                {c.evidence.riskNote && (
                  <div className="text-[11px] text-zinc-400 bg-zinc-950/60 p-2 rounded border border-zinc-800/50">
                    <span className="text-amber-400/90 font-mono">Контур риска: </span>
                    {c.evidence.riskNote}
                  </div>
                )}
              </div>
            ))}
          </div>
        </div>

        <div className="border-t border-zinc-800/80 pt-3 text-[10px] font-mono text-zinc-500 text-center">
          NO EVIDENCE → NO VERIFICATION → NO RISK CLOSURE
        </div>
      </div>
    </div>
  );
};
