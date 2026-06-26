// --- Global Application State ---
let API_BASE_URL = 'http://localhost:8000';
let currentInvestorId = '';
let faqData = [];

// --- Dom Elements ---
const elements = {
    apiInput: document.getElementById('api-url-input'),
    reconnectBtn: document.getElementById('api-reconnect-btn'),
    statusLight: document.getElementById('backend-status-light'),
    statusText: document.getElementById('backend-status-text'),
    
    investorSelect: document.getElementById('investor-select'),
    pageTitle: document.getElementById('page-title'),
    
    // Views
    navItems: document.querySelectorAll('.nav-item'),
    viewSections: document.querySelectorAll('.view-section'),
    
    // Dashboard Specific
    noInvestorOverlay: document.getElementById('no-investor-selected-overlay'),
    dashboardContent: document.getElementById('dashboard-content'),
    
    // Profile Fields
    invIndustry: document.getElementById('inv-industry'),
    invCompany: document.getElementById('inv-company'),
    invOwner: document.getElementById('inv-owner'),
    invPan: document.getElementById('inv-pan'),
    invGst: document.getElementById('inv-gst'),
    invPhone: document.getElementById('inv-phone'),
    invEmail: document.getElementById('inv-email'),
    invCity: document.getElementById('inv-city'),
    
    // Stat Counters
    statApps: document.getElementById('stat-apps'),
    statLeases: document.getElementById('stat-leases'),
    statPayments: document.getElementById('stat-payments'),
    statComplaints: document.getElementById('stat-complaints'),
    
    // Tab Panes & Headers
    tabBtns: document.querySelectorAll('.tab-btn'),
    tabPanes: document.querySelectorAll('.tab-pane'),
    
    // Tables
    tblApps: document.getElementById('tbl-applications'),
    tblLeases: document.getElementById('tbl-leases'),
    tblPayments: document.getElementById('tbl-payments'),
    tblComplaints: document.getElementById('tbl-complaints'),
    tblRequests: document.getElementById('tbl-requests'),
    tblAllInvestors: document.getElementById('tbl-all-investors'),
    tblAllPlots: document.getElementById('tbl-all-plots'),
    tblCallLogs: document.getElementById('tbl-call-logs'),
    tblCampaigns: document.getElementById('tbl-campaigns'),
    
    // FAQ & Bot
    faqAccordion: document.getElementById('faq-accordion'),
    faqSearch: document.getElementById('faq-search'),
    chatMessages: document.getElementById('chat-messages-container'),
    chatInput: document.getElementById('chat-input'),
    chatSendBtn: document.getElementById('chat-send-btn')
};

// --- Initialization ---
document.addEventListener('DOMContentLoaded', () => {
    setupEventListeners();
    checkBackendConnection();
});

// --- Event Listeners Setup ---
function setupEventListeners() {
    // API Reconnect configuration
    elements.reconnectBtn.addEventListener('click', () => {
        API_BASE_URL = elements.apiInput.value.trim();
        checkBackendConnection();
    });

    // Sidebar View Switcher
    elements.navItems.forEach(item => {
        item.addEventListener('click', (e) => {
            e.preventDefault();
            elements.navItems.forEach(nav => nav.classList.remove('active'));
            item.classList.add('active');
            
            const target = item.getAttribute('data-target');
            elements.viewSections.forEach(section => {
                section.classList.remove('active');
                if (section.id === target) {
                    section.classList.add('active');
                }
            });
            
            // Set Header Title
            elements.pageTitle.textContent = item.textContent.trim();
            
            // Refresh call logs and campaigns if that tab is selected
            if (target === 'call-logs-view') {
                loadCallLogsAndCampaigns();
            }
        });
    });

    // Investor Dropdown Selector
    elements.investorSelect.addEventListener('change', (e) => {
        currentInvestorId = e.target.value;
        if (currentInvestorId) {
            loadInvestorDetails(currentInvestorId);
        } else {
            showEmptyDashboardState();
        }
    });

    // Dashboard Detail Tabs Switcher
    elements.tabBtns.forEach(btn => {
        btn.addEventListener('click', () => {
            elements.tabBtns.forEach(b => b.classList.remove('active'));
            btn.classList.add('active');
            
            const target = btn.getAttribute('data-tab');
            elements.tabPanes.forEach(pane => {
                pane.classList.remove('active');
                if (pane.id === target) {
                    pane.classList.add('active');
                }
            });
        });
    });

    // FAQ Search Filter
    elements.faqSearch.addEventListener('input', (e) => {
        filterFAQs(e.target.value.toLowerCase());
    });

    // Bot Input Send
    elements.chatSendBtn.addEventListener('click', handleChatInput);
    elements.chatInput.addEventListener('keydown', (e) => {
        if (e.key === 'Enter') {
            handleChatInput();
        }
    });
}

// --- API Helpers ---
async function checkBackendConnection() {
    elements.statusText.textContent = "Connecting to API...";
    elements.statusLight.className = "status-indicator offline";
    
    try {
        const response = await fetch(`${API_BASE_URL}/`);
        if (response.ok) {
            elements.statusLight.className = "status-indicator online";
            elements.statusText.textContent = "API Service Online";
            loadInitialData();
        } else {
            throw new Error();
        }
    } catch (error) {
        elements.statusLight.className = "status-indicator offline";
        elements.statusText.textContent = "Connection Failed";
        console.error("Could not connect to FastAPI backend:", error);
    }
}

function loadInitialData() {
    loadInvestors();
    loadPlots();
    loadFAQs();
    loadCallLogsAndCampaigns();
}

async function loadInvestors() {
    try {
        const response = await fetch(`${API_BASE_URL}/investors`);
        const data = await response.json();
        
        // Populate Select Dropdown
        elements.investorSelect.innerHTML = '<option value="">-- Choose Investor Profile --</option>';
        data.forEach(inv => {
            const option = document.createElement('option');
            option.value = inv.investor_id;
            option.textContent = `${inv.investor_id} - ${inv.company_name}`;
            elements.investorSelect.appendChild(option);
        });

        // Populate All Investors list view
        elements.tblAllInvestors.innerHTML = '';
        data.forEach(inv => {
            const row = `
                <tr>
                    <td><strong>${inv.investor_id}</strong></td>
                    <td>${inv.company_name}</td>
                    <td>${inv.owner_name}</td>
                    <td><code>${inv.pan_number || '-'}</code></td>
                    <td><code>${inv.gst_number || '-'}</code></td>
                    <td>${inv.email}</td>
                    <td>${inv.phone}</td>
                    <td>${inv.city}</td>
                    <td><span class="badge">${inv.industry_type}</span></td>
                </tr>
            `;
            elements.tblAllInvestors.innerHTML += row;
        });

    } catch (error) {
        console.error("Error loading investors:", error);
    }
}

async function loadPlots() {
    try {
        const response = await fetch(`${API_BASE_URL}/plots`);
        const data = await response.json();
        
        elements.tblAllPlots.innerHTML = '';
        data.forEach(plot => {
            const statusClass = plot.status.toLowerCase() === 'available' ? 'success' : 'info';
            const row = `
                <tr>
                    <td><strong>${plot.plot_id}</strong></td>
                    <td>${plot.plot_no}</td>
                    <td>${plot.sector || 'N/A'}</td>
                    <td>${plot.industrial_area}</td>
                    <td>${plot.size_sq_m.toLocaleString()}</td>
                    <td><span class="pill ${statusClass}">${plot.status}</span></td>
                    <td>₹${plot.price.toLocaleString()}</td>
                </tr>
            `;
            elements.tblAllPlots.innerHTML += row;
        });
    } catch (error) {
        console.error("Error loading plots:", error);
    }
}

async function loadFAQs() {
    try {
        const response = await fetch(`${API_BASE_URL}/faqs`);
        faqData = await response.json();
        renderFAQs(faqData);
    } catch (error) {
        console.error("Error loading FAQs:", error);
    }
}

function renderFAQs(faqs) {
    elements.faqAccordion.innerHTML = '';
    
    if (faqs.length === 0) {
        elements.faqAccordion.innerHTML = '<div style="padding: 20px; color: var(--text-secondary);">No questions found.</div>';
        return;
    }

    faqs.forEach(faq => {
        const faqItem = document.createElement('div');
        faqItem.className = 'faq-item';
        
        faqItem.innerHTML = `
            <div class="faq-question">
                <span>[${faq.category.toUpperCase()}] ${faq.question}</span>
                <i class="fa-solid fa-chevron-down"></i>
            </div>
            <div class="faq-answer">
                ${faq.answer}
            </div>
        `;
        
        faqItem.querySelector('.faq-question').addEventListener('click', () => {
            const isOpen = faqItem.classList.contains('open');
            document.querySelectorAll('.faq-item').forEach(item => item.classList.remove('open'));
            
            if (!isOpen) {
                faqItem.classList.add('open');
            }
        });
        
        elements.faqAccordion.appendChild(faqItem);
    });
}

function filterFAQs(query) {
    const filtered = faqData.filter(faq => 
        faq.question.toLowerCase().includes(query) || 
        faq.answer.toLowerCase().includes(query) ||
        faq.category.toLowerCase().includes(query)
    );
    renderFAQs(filtered);
}

// --- Load Call Logs & Campaigns ---
async function loadCallLogsAndCampaigns() {
    try {
        // Fetch Call Logs
        const callsResponse = await fetch(`${API_BASE_URL}/call-logs`);
        const callLogs = await callsResponse.json();
        
        elements.tblCallLogs.innerHTML = '';
        callLogs.forEach(call => {
            let statusClass = 'success';
            if (call.call_status === 'no-answer') statusClass = 'danger';
            if (call.call_status === 'busy') statusClass = 'warning';
            
            elements.tblCallLogs.innerHTML += `
                <tr>
                    <td><strong>${call.id}</strong></td>
                    <td>${call.phone_number}</td>
                    <td><span class="pill info">${call.direction}</span></td>
                    <td><span class="pill ${statusClass}">${call.call_status}</span></td>
                    <td>${call.duration_seconds} sec</td>
                    <td><code>${call.digits_pressed || '-'}</code></td>
                    <td class="transcript-cell"><small>${call.transcript_log || '<em>No audio transcript</em>'}</small></td>
                </tr>
            `;
        });

        // Fetch Campaigns
        const campsResponse = await fetch(`${API_BASE_URL}/campaigns`);
        const campaigns = await campsResponse.json();
        
        elements.tblCampaigns.innerHTML = '';
        campaigns.forEach(camp => {
            let statusClass = 'warning';
            if (camp.status === 'active') statusClass = 'success';
            
            elements.tblCampaigns.innerHTML += `
                <tr>
                    <td><strong>${camp.id}</strong></td>
                    <td>${camp.name}</td>
                    <td><span class="badge">${camp.campaign_type}</span></td>
                    <td><span class="pill ${statusClass}">${camp.status}</span></td>
                    <td>${new Date(camp.scheduled_start).toLocaleString()}</td>
                    <td>${camp.max_retries} retries</td>
                    <td><span class="badge">${camp.targets.length} targets</span></td>
                </tr>
            `;
        });

    } catch (error) {
        console.error("Error loading call logs & campaigns:", error);
    }
}

// --- Load Investor Dashboard ---
async function loadInvestorDetails(id) {
    try {
        const response = await fetch(`${API_BASE_URL}/investors/${id}`);
        if (!response.ok) throw new Error("Failed to load investor profile");
        
        const details = await response.json();
        
        // Show panel
        elements.noInvestorOverlay.classList.add('hide');
        elements.dashboardContent.classList.remove('hide');
        
        // Fill profile details
        elements.invIndustry.textContent = details.industry_type;
        elements.invCompany.textContent = details.company_name;
        elements.invOwner.textContent = details.owner_name;
        elements.invPan.textContent = details.pan_number || '-';
        elements.invGst.textContent = details.gst_number || '-';
        elements.invPhone.textContent = details.phone;
        elements.invEmail.textContent = details.email;
        elements.invCity.textContent = details.city;

        // Render Tables & Update Stats
        updateDashboardTablesAndStats(details);
        
    } catch (error) {
        console.error("Error loading investor details:", error);
    }
}

function updateDashboardTablesAndStats(data) {
    // 1. Applications
    elements.tblApps.innerHTML = '';
    data.applications.forEach(app => {
        let statusClass = 'warning';
        if (app.status.toLowerCase() === 'approved') statusClass = 'success';
        if (app.status.toLowerCase() === 'rejected') statusClass = 'danger';
        
        elements.tblApps.innerHTML += `
            <tr>
                <td><strong>${app.application_id}</strong></td>
                <td>${app.plot_no}</td>
                <td>${app.application_date}</td>
                <td><span class="pill ${statusClass}">${app.status}</span></td>
                <td>${app.pending_action}</td>
                <td><small>${app.reviewer_notes || '-'}</small></td>
            </tr>
        `;
    });
    elements.statApps.textContent = data.applications.length;

    // 2. Leases
    elements.tblLeases.innerHTML = '';
    let activeLeases = 0;
    data.leases.forEach(lease => {
        let statusClass = 'success';
        if (lease.status.toLowerCase() === 'expired') statusClass = 'danger';
        if (lease.status.toLowerCase().includes('renewal')) statusClass = 'warning';
        
        if (lease.status.toLowerCase() === 'active') activeLeases++;
        
        elements.tblLeases.innerHTML += `
            <tr>
                <td><strong>${lease.lease_id}</strong></td>
                <td>${lease.plot_no}</td>
                <td>${lease.lease_start}</td>
                <td>${lease.lease_end}</td>
                <td><span class="pill ${statusClass}">${lease.status}</span></td>
                <td>₹${lease.monthly_billing_rate.toLocaleString()}</td>
                <td>₹${lease.security_deposit.toLocaleString()}</td>
            </tr>
        `;
    });
    elements.statLeases.textContent = activeLeases;

    // 3. Payments
    elements.tblPayments.innerHTML = '';
    let pendingPaymentSum = 0;
    data.payments.forEach(pay => {
        let statusClass = 'success';
        if (pay.status.toLowerCase() === 'pending') statusClass = 'warning';
        if (pay.status.toLowerCase() === 'overdue') statusClass = 'danger';
        
        pendingPaymentSum += pay.amount_due;
        
        elements.tblPayments.innerHTML += `
            <tr>
                <td><strong>${pay.payment_id}</strong></td>
                <td><span class="badge">${pay.payment_type}</span></td>
                <td>₹${pay.amount_due.toLocaleString()}</td>
                <td>${pay.due_date || 'N/A'}</td>
                <td><span class="pill ${statusClass}">${pay.status}</span></td>
                <td><code>${pay.transaction_id || '-'}</code></td>
                <td>${pay.payment_method || '-'}</td>
            </tr>
        `;
    });
    elements.statPayments.textContent = `₹${pendingPaymentSum.toLocaleString()}`;

    // 4. Complaints
    elements.tblComplaints.innerHTML = '';
    let openComplaints = 0;
    data.complaints.forEach(comp => {
        let statusClass = 'warning';
        if (comp.status.toLowerCase() === 'resolved') statusClass = 'success';
        if (comp.status.toLowerCase() === 'assigned') statusClass = 'info';
        if (comp.status.toLowerCase() === 'open') {
            statusClass = 'danger';
            openComplaints++;
        }
        if (comp.status.toLowerCase().includes('progress')) {
            openComplaints++;
        }
        
        elements.tblComplaints.innerHTML += `
            <tr>
                <td><strong>${comp.ticket_id}</strong></td>
                <td><span class="badge">${comp.category}</span></td>
                <td><span class="badge">${comp.priority}</span></td>
                <td>${comp.issue}</td>
                <td><span class="pill ${statusClass}">${comp.status}</span></td>
                <td><small>${comp.resolution_details || 'No notes yet'}</small></td>
            </tr>
        `;
    });
    elements.statComplaints.textContent = openComplaints;

    // 5. Service Requests
    elements.tblRequests.innerHTML = '';
    data.service_requests.forEach(req => {
        let statusClass = 'warning';
        if (req.status.toLowerCase() === 'completed') statusClass = 'success';
        if (req.status.toLowerCase() === 'in progress') statusClass = 'info';
        
        elements.tblRequests.innerHTML += `
            <tr>
                <td><strong>${req.request_id}</strong></td>
                <td>${req.request_type}</td>
                <td>${req.description || '-'}</td>
                <td>${req.target_completion_date || '-'}</td>
                <td><span class="pill ${statusClass}">${req.status}</span></td>
            </tr>
        `;
    });
}

function showEmptyDashboardState() {
    elements.noInvestorOverlay.classList.remove('hide');
    elements.dashboardContent.classList.add('hide');
    elements.statApps.textContent = '0';
    elements.statLeases.textContent = '0';
    elements.statPayments.textContent = '₹0';
    elements.statComplaints.textContent = '0';
}

// --- Chatbot Simulation Logic ---
function handleChatInput() {
    const text = elements.chatInput.value.trim();
    if (!text) return;
    
    appendMessage(text, 'user');
    elements.chatInput.value = '';
    
    setTimeout(() => {
        const response = getBotResponse(text);
        appendMessage(response, 'bot');
    }, 600);
}

function appendMessage(text, sender) {
    const messageDiv = document.createElement('div');
    messageDiv.className = `chat-message ${sender}`;
    messageDiv.innerHTML = `<div class="message-content">${text}</div>`;
    elements.chatMessages.appendChild(messageDiv);
    elements.chatMessages.scrollTop = elements.chatMessages.scrollHeight;
}

function getBotResponse(input) {
    const cleanInput = input.toLowerCase();
    
    if (cleanInput.includes('hello') || cleanInput.includes('hi ') || cleanInput.includes('hey')) {
        return "Hi there! How can I help you today with your UPSIDA portal queries?";
    }
    
    for (let faq of faqData) {
        const keywords = faq.question.toLowerCase().split(' ');
        let matchCount = 0;
        keywords.forEach(word => {
            if (word.length > 3 && cleanInput.includes(word)) {
                matchCount++;
            }
        });
        if (matchCount >= 2) {
            return `Here is what I found regarding your question:<br><br><strong>"${faq.question}"</strong><br>Answer: ${faq.answer}`;
        }
    }
    
    if (cleanInput.includes('complaint') || cleanInput.includes('ticket')) {
        return "You can view complaints associated with your profile under the <strong>Complaints</strong> tab on the Dashboard. To raise a new ticket, contact the UPSIDA Help Desk or submit a complaint form at the nearest district office.";
    }
    
    if (cleanInput.includes('plot') || cleanInput.includes('available')) {
        return "To view all available plots, select the <strong>Available Plots</strong> option from the sidebar. You can also apply for available plots by logging in as an investor.";
    }
    
    if (cleanInput.includes('payment') || cleanInput.includes('due') || cleanInput.includes('money')) {
        return "You can check outstanding balances under the <strong>Payments</strong> tab in your Dashboard profile. If a payment is pending or overdue, it lists the amount and due date.";
    }

    if (cleanInput.includes('lease') || cleanInput.includes('agreement')) {
        return "Lease details (including start, end dates, and status like 'Active' or 'Expired') are listed under the <strong>Leases</strong> tab. To renew, navigate to Service Requests.";
    }

    return "I'm not fully sure about that query, but I have noted it. You can check the <strong>Help & FAQ</strong> section on the sidebar, or contact the UPSIDA support line for detailed help.";
}
