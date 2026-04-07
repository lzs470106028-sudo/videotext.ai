const extractBtn = document.getElementById('extractBtn');
const pasteBtn = document.getElementById('pasteBtn');
const clearBtn = document.getElementById('clearBtn');
const urlInput = document.getElementById('urlInput');
const loading = document.getElementById('loading');
const result = document.getElementById('result');
const textOutput = document.getElementById('textOutput');
const langSpan = document.getElementById('lang');
const copyBtn = document.getElementById('copyBtn');
const downloadBtn = document.getElementById('downloadBtn');

pasteBtn.addEventListener('click', async () => {
    try {
        const text = await navigator.clipboard.readText();
        urlInput.value = text.trim();
    } catch (err) {
        alert('粘贴失败，请手动粘贴');
    }
});

clearBtn.addEventListener('click', () => {
    urlInput.value = '';
    result.classList.add('hidden');
});

extractBtn.addEventListener('click', async () => {
    const url = urlInput.value.trim();
    if (!url) {
        alert('请输入视频链接！');
        return;
    }

    loading.classList.remove('hidden');
    result.classList.add('hidden');
    extractBtn.disabled = true;
    extractBtn.innerHTML = '<i class="fas fa-spinner fa-spin"></i> 提取中...';

    try {
        const res = await fetch('/extract', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ url })
        });

        const data = await res.json();

        if (data.success) {
            textOutput.textContent = data.text || '（无识别到文字）';
            langSpan.textContent = data.language === 'zh' ? '中文' : 
                                 data.language === 'en' ? '英文' : data.language;
            result.classList.remove('hidden');
        } else {
            alert('提取失败：' + (data.error || '未知错误'));
        }
    } catch (err) {
        alert('请求失败，请稍后重试');
        console.error(err);
    } finally {
        loading.classList.add('hidden');
        extractBtn.disabled = false;
        extractBtn.innerHTML = '<i class="fas fa-magic"></i> 提取文案';
    }
});

copyBtn.addEventListener('click', () => {
    navigator.clipboard.writeText(textOutput.textContent);
    copyBtn.innerHTML = '<i class="fas fa-check"></i> 已复制';
    setTimeout(() => {
        copyBtn.innerHTML = '<i class="fas fa-copy"></i> 复制文案';
    }, 2000);
});

downloadBtn.addEventListener('click', () => {
    const text = textOutput.textContent;
    const blob = new Blob([text], { type: 'text/plain' });
    const a = document.createElement('a');
    a.href = URL.createObjectURL(blob);
    a.download = '视频文案.txt';
    a.click();
});