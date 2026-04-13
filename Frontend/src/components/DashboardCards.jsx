import React from 'react';
import { ClipboardList, Users, Server, RefreshCw } from 'lucide-react';
import styles from './DashboardCards.module.css';

const DashboardCards = () => {
  const cards = [
    {
      id: 1,
      title: 'LIVE DATA',
      value: '1,284',
      subtext: 'Total Surveys Collected',
      icon: <ClipboardList size={20} color="#1d4ed8" />,
      color: '#1d4ed8',
      bgClass: '#eff6ff'
    },
    {
      id: 2,
      title: 'FIELD FORCE',
      value: '42',
      subtext: 'Active Agents Online',
      icon: <Users size={20} color="#b45309" />,
      color: '#f59e0b',
      bgClass: '#fef3c7'
    },
    {
      id: 3,
      title: 'INFRASTRUCTURE',
      value: '99.9%',
      subtext: 'System Health Score',
      icon: <Server size={20} color="#4338ca" />,
      color: '#4338ca',
      bgClass: '#e0e7ff'
    },
    {
      id: 4,
      title: 'QUEUE',
      value: '12',
      subtext: 'Pending Sync Operations',
      icon: <RefreshCw size={20} color="#b91c1c" />,
      color: '#ef4444',
      bgClass: '#fee2e2'
    }
  ];

  return (
    <div className={styles.grid}>
      {cards.map(card => (
        <div key={card.id} className={`card ${styles.card}`} style={{ borderLeftColor: card.color }}>
          <div className={styles.cardHeader}>
            <div className={styles.iconWrapper} style={{ backgroundColor: card.bgClass }}>
              {card.icon}
            </div>
            <span className={styles.label}>{card.title}</span>
          </div>
          <div className={styles.value}>{card.value}</div>
          <div className={styles.subtext}>{card.subtext}</div>
        </div>
      ))}
    </div>
  );
};

export default DashboardCards;
