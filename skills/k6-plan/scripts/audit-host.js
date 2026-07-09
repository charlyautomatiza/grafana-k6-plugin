#!/usr/bin/env node

const { freemem, cpus } = require('node:os');
const { execSync } = require('node:child_process');
const { readFileSync } = require('node:fs');

function safeExec(command) {
  try {
    return execSync(command, { encoding: 'utf8', stdio: ['ignore', 'pipe', 'ignore'] }).trim();
  } catch {
    return null;
  }
}

function getFdLimit() {
  if (process.platform === 'win32') {
    return null;
  }

  const value = safeExec('ulimit -n');
  if (!value) {
    return null;
  }

  const parsed = Number.parseInt(value, 10);
  return Number.isFinite(parsed) ? parsed : null;
}

function getEphemeralPortBudget() {
  if (process.platform === 'linux') {
    try {
      const content = readFileSync('/proc/sys/net/ipv4/ip_local_port_range', 'utf8').trim();
      const parts = content.split(/\s+/).map((segment) => Number.parseInt(segment, 10));
      if (parts.length === 2 && Number.isFinite(parts[0]) && Number.isFinite(parts[1]) && parts[1] > parts[0]) {
        return parts[1] - parts[0] + 1;
      }
    } catch {
      return null;
    }
  }

  if (process.platform === 'darwin') {
    const first = safeExec('sysctl -n net.inet.ip.portrange.first');
    const last = safeExec('sysctl -n net.inet.ip.portrange.last');
    const firstParsed = first ? Number.parseInt(first, 10) : Number.NaN;
    const lastParsed = last ? Number.parseInt(last, 10) : Number.NaN;

    if (Number.isFinite(firstParsed) && Number.isFinite(lastParsed) && lastParsed > firstParsed) {
      return lastParsed - firstParsed + 1;
    }
  }

  return null;
}

function toGiB(bytes) {
  return Number((bytes / (1024 ** 3)).toFixed(2));
}

const freeMemBytes = freemem();
const machineProfile = {
  logical_cpu: cpus().length,
  free_ram_gb: toGiB(freeMemBytes),
  free_mem_mb: Math.round(freeMemBytes / (1024 * 1024)),
  fd_limit: getFdLimit(),
  ephemeral_port_budget: getEphemeralPortBudget(),
  platform: process.platform,
};

process.stdout.write(`${JSON.stringify(machineProfile)}\n`);