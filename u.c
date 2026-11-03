/* The U device in ISO C99. Universal device, unknown device, U.
   Three faces: '1', '0' and 'u'. Same four functions, same 22-character tape.
   PROVENANCE.md records contributions. Equal tables do not prove authorship. */
#include <ctype.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

static char u(const char *why) {
    if (!why) return 0;
    while (*why) {
        if (!isspace((unsigned char)*why)) return 'u';
        why++;
    }
    return 0;
}

static char face(char v) {
    if (v != '1' && v != '0' && v != 'u') exit(1);
    return v;
}

static char u_not(char a) {
    face(a);
    return a == 'u' ? 'u' : (a == '1' ? '0' : '1');
}

static char u_and(char a, char b) {
    face(a); face(b);
    if (a == '0' || b == '0') return '0';
    return (a == 'u' || b == 'u') ? 'u' : '1';
}

static char u_or(char a, char b) {
    face(a); face(b);
    if (a == '1' || b == '1') return '1';
    return (a == 'u' || b == 'u') ? 'u' : '0';
}

int main(void) {
    const char faces[3] = {'1', '0', 'u'};
    const char *known = "01u10u000u0u11110u1uu1";
    char t[23];
    int k = 0;
    for (int i = 0; i < 3; i++) t[k++] = u_not(faces[i]);
    for (int i = 0; i < 3; i++)
        for (int j = 0; j < 3; j++) t[k++] = u_and(faces[i], faces[j]);
    for (int i = 0; i < 3; i++)
        for (int j = 0; j < 3; j++) t[k++] = u_or(faces[i], faces[j]);
    t[k++] = (u(NULL) == 0 && u("   ") == 0 && u("measure") == 'u') ? '1' : '0';
    t[k] = '\0';
    printf("tape       %s\n", t);
    printf("known      %s\n", known);
    printf("match      %s\n", strcmp(t, known) == 0 ? "1" : "0");
    printf("all is     %c\n", u_or('u', u_not('u')));
    printf("and isn't  %c\n", u_and('u', u_not('u')));
    return strcmp(t, known) == 0 ? 0 : 1;
}
