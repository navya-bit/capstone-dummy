import { useState, useEffect, useRef } from 'react';
import { useNavigate } from 'react-router-dom';

function useRevealOnScroll() {
  const ref = useRef(null);
  useEffect(() => {
    const observer = new IntersectionObserver(
      ([entry]) => {
        if (entry.isIntersecting) {
          entry.target.classList.add('revealed');
        }
      },
      { threshold: 0.15 }
    );
    if (ref.current) observer.observe(ref.current);
    return () => observer.disconnect();
  }, []);
  return ref;
}

export default function HomePage() {
  const navigate = useNavigate();
  const [riskScore, setRiskScore] = useState(0);
  const featuresRef = useRevealOnScroll();
  const techRef = useRevealOnScroll();
  const footerRef = useRevealOnScroll();

  useEffect(() => {
    let current = 0;
    const target = 72;
    const increment = target / 20;
    const interval = setInterval(() => {
      current += increment;
      if (current >= target) {
        setRiskScore(Math.round(target));
        clearInterval(interval);
      } else {
        setRiskScore(Math.round(current));
      }
    }, 60);
    return () => clearInterval(interval);
  }, []);

  const riskItems = [
    { severity: 'HIGH', text: 'Marking-only confidentiality clause' },
    { severity: 'HIGH', text: '1-year term, no trade secret carve-out' },
    { severity: 'MED', text: 'Foreign jurisdiction clause detected' },
    { severity: 'MED', text: 'Residuals clause in exclusions' },
    { severity: 'LOW', text: 'Dispute resolution mechanism absent' },
  ];

  const features = [
    {
      num: '01',
      name: 'Instant Risk Detection',
      desc: 'AI flags deviations from your company playbook in seconds with institutional-grade precision',
      icon: '⚡',
    },
    {
      num: '02',
      name: 'Evidence-Based Analysis',
      desc: 'Every recommendation backed by 368 historical precedents and legal precedent database',
      icon: '📊',
    },
    {
      num: '03',
      name: 'Playbook-Grounded',
      desc: 'Position language drawn from legally-validated standard positions and enterprise playbooks',
      icon: '📋',
    },
  ];

  return (
    <div className="w-full min-h-screen bg-surface-50">
      {/* HERO SECTION */}
      <section className="relative w-full min-h-screen grid grid-cols-1 md:grid-cols-2 lg:mx-auto max-w-7xl px-6 md:px-12 py-24 items-center">
        
        {/* Soft Background Blurs */}
        <div className="absolute top-1/4 left-1/4 w-96 h-96 bg-brand-100 rounded-full mix-blend-multiply filter blur-3xl opacity-50 animate-pulse-soft"></div>
        <div className="absolute bottom-1/4 right-1/4 w-96 h-96 bg-indigo-100 rounded-full mix-blend-multiply filter blur-3xl opacity-50 animate-pulse-soft" style={{animationDelay: '1s'}}></div>

        {/* LEFT COLUMN */}
        <div className="relative z-10 flex flex-col justify-center items-start space-y-8 stagger-children">
          {/* Eyebrow */}
          <div className="inline-flex items-center px-3 py-1 rounded-full bg-brand-50 border border-brand-100 text-brand-700 text-xs font-semibold tracking-wide uppercase">
            Platform 2.0
          </div>
          
          {/* Hero title */}
          <h1 className="text-5xl md:text-6xl font-extrabold text-surface-900 leading-tight tracking-tight">
            Contract <br />
            <span className="text-gradient">Risk</span>
            <br />
            Eliminated.
          </h1>

          {/* Subtitle */}
          <p className="text-base text-surface-800 max-w-md leading-relaxed font-mono">
            AI-powered NDA analysis combining hybrid knowledge graph, RAG, and enterprise LLM inference for institutional-grade contract review.
          </p>

          {/* Buttons */}
          <div className="flex flex-wrap gap-4 pt-2">
            <button
              onClick={() => navigate('/analysis')}
              className="btn-primary"
            >
              Analyze Contract
            </button>
            <button className="btn-ghost">
              Learn More
            </button>
          </div>

          {/* Stats */}
          <div className="grid grid-cols-3 gap-8 pt-8 border-t border-surface-200 mt-8 w-full">
            {[
              { value: '368', label: 'Precedents' },
              { value: '94%', label: 'Accuracy' },
              { value: '<3s', label: 'Analysis Time' },
            ].map((stat, idx) => (
              <div key={idx} className="flex flex-col">
                <span className="text-3xl font-bold text-surface-900">{stat.value}</span>
                <span className="text-xs font-mono text-surface-800 uppercase tracking-widest mt-1 opacity-60">
                  {stat.label}
                </span>
              </div>
            ))}
          </div>
        </div>

        {/* RIGHT COLUMN */}
        <div className="relative z-10 hidden md:flex items-center justify-center p-8 lg:p-16">
          {/* Risk Card */}
          <div className="card-light flex flex-col w-full max-w-sm animate-fade-in shadow-xl hover:-translate-y-1 transition duration-500">
            {/* Card Header */}
            <div className="flex items-center space-x-2 px-6 py-4 border-b border-surface-100">
              <span className="w-2.5 h-2.5 rounded-full bg-emerald-500 animate-pulse"></span>
              <span className="text-xs font-bold uppercase tracking-wider text-surface-800">Risk Analysis</span>
            </div>

            {/* Risk Items */}
            <div className="flex flex-col">
              {riskItems.map((item, idx) => {
                const isHigh = item.severity === 'HIGH';
                const isMed = item.severity === 'MED';
                const badgeClass = isHigh ? 'badge-high' : isMed ? 'badge-medium' : 'badge-low';
                return (
                  <div key={idx} className="flex items-start px-6 py-4 border-b border-surface-50 gap-4 transition-colors hover:bg-surface-50">
                    <span className={`badge ${badgeClass} mt-0.5`}>
                      {item.severity}
                    </span>
                    <span className="text-sm text-surface-800 font-mono leading-snug">
                      {item.text}
                    </span>
                  </div>
                );
              })}
            </div>

            {/* Card Footer */}
            <div className="px-6 py-5 flex items-center bg-surface-50 rounded-b-xl border-t border-surface-100">
              <span className="text-xs font-semibold uppercase tracking-wider text-surface-800 mr-4">Risk Score</span>
              <span className="text-3xl font-bold text-surface-900 mr-4">{riskScore}</span>
              <div className="flex-1 h-2 bg-surface-200 rounded-full overflow-hidden">
                <div 
                  className="h-full bg-amber-500 transition-all duration-1000 ease-out" 
                  style={{ width: `${riskScore}%` }}
                ></div>
              </div>
            </div>
          </div>
        </div>
      </section>

      {/* FEATURES SECTION */}
      <section ref={featuresRef} className="reveal-section bg-white border-y border-surface-200">
        <div className="max-w-7xl mx-auto px-6 md:px-12 py-24">
          <div className="text-center mb-16">
            <h2 className="text-3xl font-bold text-surface-900 mb-4">Unprecedented Accuracy</h2>
            <p className="text-surface-800 max-w-2xl mx-auto font-mono text-sm leading-relaxed">
              Our unique architecture ensures every analysis is grounded in verified legal reality.
            </p>
          </div>
          <div className="grid grid-cols-1 md:grid-cols-3 gap-8">
            {features.map((feature, idx) => (
              <div key={idx} className="card-light p-8 card-hover">
                <div className="flex items-center justify-between mb-8">
                  <span className="text-5xl font-black text-surface-200">{feature.num}</span>
                  <span className="text-3xl bg-brand-50 p-3 rounded-xl">{feature.icon}</span>
                </div>
                <h3 className="text-lg font-bold text-surface-900 mb-2">{feature.name}</h3>
                <p className="text-sm font-mono text-surface-800 leading-relaxed opacity-80">
                  {feature.desc}
                </p>
              </div>
            ))}
          </div>
        </div>
      </section>

      {/* FOOTER */}
      <footer ref={footerRef} className="reveal-section bg-surface-50 border-t border-surface-200">
        <div className="max-w-7xl mx-auto px-6 md:px-12 py-12 flex flex-col md:flex-row justify-between items-center gap-8">
          <div className="flex items-center space-x-3">
            <div className="w-10 h-10 flex items-center justify-center bg-brand-600 text-white font-bold text-lg rounded-xl shadow-sm">
              L
            </div>
            <div>
              <div className="text-base font-bold text-surface-900">LexAI</div>
              <div className="text-xs font-mono text-surface-800">Legal AI Co-Pilot</div>
            </div>
          </div>

          <div className="flex space-x-6 text-xs font-mono text-surface-800 text-center md:text-left">
            <span>Powered by LLaMA 3.3 70B & Neo4j</span>
          </div>

          <div className="text-xs font-mono text-surface-800 opacity-60">
            © {new Date().getFullYear()} LexAI — Capstone Team 33. All rights reserved.
          </div>
        </div>
      </footer>
    </div>
  );
}
