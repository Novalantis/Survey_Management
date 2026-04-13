import React, { useState } from 'react';
import { FileText, CheckCircle2, ChevronLeft, ChevronRight, Save, Paperclip, QrCode } from 'lucide-react';
import { api } from '../services/api';
import { useError } from '../context/ErrorContext';
import { handleApiError } from '../utils/errorHandler';
import styles from './FillSurvey.module.css';

const FillSurvey = () => {
  const [selectedLandUse, setSelectedLandUse] = useState('Commercial High-Density');
  const [selectedInfra, setSelectedInfra] = useState(['Subterranean Cabling', 'Fiber Optic Node', 'Public Transit Shelter']);
  const [degradation, setDegradation] = useState('Moderate');
  const { showError } = useError();

  const handleSaveDraft = async () => {
    try { await api.surveys.resumeDraft('FORM-4412'); }
    catch (err) { /* API automatically triggers ErrorAlert */ }
  };

  const handleUploadMedia = async () => {
    try { await api.surveys.uploadMedia(); }
    catch (err) { /* API automatically triggers ErrorAlert */ }
  };
  const handleInfraToggle = (item) => {
    if (selectedInfra.includes(item)) {
       setSelectedInfra(selectedInfra.filter(i => i !== item));
    } else {
       setSelectedInfra([...selectedInfra, item]);
    }
  };

  return (
    <div className={styles.container}>
      <div className={styles.formHeader}>
        <div className={styles.headerLeft}>
          <div className={styles.formMeta}>
            <FileText size={16} /> OPERATIONAL FORM #4412
          </div>
          <h1 className={styles.formTitle}>Urban Infrastructure Assessment</h1>
          <p className={styles.formSubtitle}>Section 3: Environmental Impact & Zoning Compliance</p>
        </div>
        <div className={styles.headerRight}>
          <div className={styles.progressLabel}>CURRENT PROGRESS <span className={styles.progressPercent}>65%</span></div>
          <div className={styles.progressBarWrapper}>
            <div className={styles.progressBar} style={{width: '65%'}}></div>
          </div>
        </div>
      </div>

      <div className={styles.questionCard}>
        <div className={styles.questionTitle}>
          <span className={styles.qNum}>3.1</span> What is the primary land-use classification observed at the coordinates?
        </div>
        <div className={styles.radioGrid}>
           {['Residential-A (Single Unit)', 'Commercial High-Density', 'Industrial (Light Manufacturing)', 'Protected Green Belt'].map(item => (
             <div 
               key={item} 
               className={`${styles.radioOption} ${selectedLandUse === item ? styles.radioSelected : ''}`}
               onClick={() => setSelectedLandUse(item)}
             >
                {item}
                <div className={styles.radioCircle}>
                  {selectedLandUse === item && <div className={styles.radioInner} />}
                </div>
             </div>
           ))}
        </div>
      </div>

      <div className={styles.questionCard}>
        <div className={styles.questionTitle}>
          <span className={styles.qNum}>3.2</span> Identify visible infrastructure elements (Select all that apply)
        </div>
        <p className={styles.qNote}>Note: Multiple visual confirmations required for utility lines.</p>
        <div className={styles.checkGrid}>
           {['Subterranean Cabling', 'Stormwater Drainage', 'Fiber Optic Node', 'HV Transformers', 'Public Transit Shelter'].map(item => (
             <div 
               key={item} 
               className={styles.checkOption}
               onClick={() => handleInfraToggle(item)}
             >
                <div className={`${styles.checkBox} ${selectedInfra.includes(item) ? styles.checkBoxActive : ''}`}>
                  {selectedInfra.includes(item) && <CheckCircle2 size={16} strokeWidth={3} color="white" />}
                </div>
                {item}
             </div>
           ))}
        </div>
      </div>

      <div className={styles.questionCard} style={{position: 'relative'}}>
        <div className={styles.questionTitle}>
          <span className={styles.qNum}>3.3</span> Rate the current state of structural degradation visible from the street level
        </div>
        <div className={styles.ratingScale}>
           {['NEGLIGIBLE', 'MINOR', 'MODERATE', 'SIGNIFICANT', 'CRITICAL'].map(item => (
             <div 
               key={item} 
               className={styles.ratingItem}
               onClick={() => setDegradation(item)}
             >
                <div className={styles.ratingCircleWrapper}>
                  <div className={`${styles.ratingCircle} ${degradation.toUpperCase() === item ? styles.ratingCircleActive : ''}`}>
                     {degradation.toUpperCase() === item && <div className={styles.ratingCircleInner} />}
                  </div>
                </div>
                <span className={styles.ratingLabel}>{item}</span>
             </div>
           ))}
        </div>
        <button className={styles.scanBtn} onClick={() => console.log('[UI Handler] QR Scanner activated')}>
          <QrCode size={24} color="white" />
        </button>
      </div>

      <div className={styles.questionCard}>
        <div className={styles.questionTitle}>
          <span className={styles.qNum}>3.4</span> Additional Field Observations
        </div>
        <p className={styles.qNote}>Provide any relevant narrative context for the previous answers.</p>
        <div className={styles.textAreaContainer}>
           <textarea 
             className={styles.textArea} 
             placeholder="Describe specific instances of masonry weathering or seismic reinforcements..."
           ></textarea>
           <div className={styles.textAreaFooter}>
             <span className={styles.charCount}>CHARACTER COUNT: 242/1000</span>
             <button className={styles.attachBtn} onClick={handleUploadMedia}><Paperclip size={16} /> Attach Media Evidence</button>
           </div>
        </div>
      </div>

      <div className={styles.formActions}>
        <button className={styles.btnSecondary} onClick={() => console.log('[UI Handler] Navigate to Previous Section')}><ChevronLeft size={18} /> Previous Section</button>
        <div style={{display: 'flex', gap: '1rem'}}>
          <button className={styles.btnDraft} onClick={handleSaveDraft}><Save size={18} /> Save Draft</button>
          <button className={styles.btnPrimary} onClick={() => console.log('[UI Handler] Navigate to Section 4')}>Next: Section 4 <ChevronRight size={18} /></button>
        </div>
      </div>

      <div className={styles.footer}>
        <div className={styles.protocolText}>SURVEY MANAGEMENT PROTOCOL</div>
        <div className={styles.seals}>
          <div className={styles.seal}></div>
          <div className={styles.seal}></div>
        </div>
      </div>
    </div>
  );
};

export default FillSurvey;
